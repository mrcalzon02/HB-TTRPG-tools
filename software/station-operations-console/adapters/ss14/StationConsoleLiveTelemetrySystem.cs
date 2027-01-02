#nullable enable
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Numerics;
using System.Text;
using System.Text.Json;
using Robust.Server.Player;
using Robust.Shared.ContentPack;
using Robust.Shared.Enums;
using Robust.Shared.GameObjects;
using Robust.Shared.IoC;
using Robust.Shared.Map;
using Robust.Shared.Map.Components;
using Robust.Shared.Timing;

namespace Content.Server._AsterReach.Telemetry;

/// <summary>
/// Owner-operated, opt-in local live telemetry. Off by default; no network
/// endpoint, authentication bypass, administration commands or game-state writes.
/// Captures native maps and current networked sessions on the simulation thread.
/// </summary>
public sealed partial class StationConsoleLiveTelemetrySystem : EntitySystem
{
    [Dependency] private readonly IPlayerManager _telemetryPlayerManager = default!;
    [Dependency] private readonly SharedTransformSystem _telemetryPlayerTransform = default!;
    [Dependency] private readonly IResourceManager _telemetryResources = default!;
    [Dependency] private readonly IGameTiming _telemetryTiming = default!;

    private static readonly TimeSpan PublicationInterval = TimeSpan.FromSeconds(3);
    private const long MaximumSnapshotBytes = 8 * 1024 * 1024;
    private const string FileName = "station-console-live.json";
    private bool _telemetryEnabled;
    private bool _telemetryWriteHeld;
    private TimeSpan _telemetryNext;

    public override void Initialize()
    {
        base.Initialize();
        // The desktop manager has to set this explicitly on the chosen server
        // process; existing unattended runs do not expose live tracking.
        _telemetryEnabled = OperatingSystem.IsLinux() &&
            Environment.GetEnvironmentVariable("ASTER_REACH_STATION_CONSOLE_LIVE") == "1";
    }

    public override void Update(float frameTime)
    {
        base.Update(frameTime);
        if (!_telemetryEnabled || _telemetryTiming.RealTime < _telemetryNext)
            return;

        _telemetryNext = _telemetryTiming.RealTime + PublicationInterval;
        try
        {
            PublishNativeSnapshot();
            _telemetryWriteHeld = false;
        }
        catch (Exception ex)
        {
            // Monitoring is nonessential. A failed snapshot retains the prior
            // complete file (reader checks PID and timestamp); never stops the game.
            if (!_telemetryWriteHeld)
                Log.Warning($"Local station console telemetry held: {ex.GetType().Name}");
            _telemetryWriteHeld = true;
        }
    }

    // These names are the wire schema. IDs are stable only within the running
    // server PID. Never include account IDs, login names, IPs or connection secrets.
    private sealed record LivePlayer(string id, string name, string status,
        string? map_id, string? grid_id, float? x, float? y, string? coordinate_space,
        int? tile_size);

    private static string NumberId(int value) => value.ToString(CultureInfo.InvariantCulture);
    private static bool Finite(Vector2 point) => float.IsFinite(point.X) && float.IsFinite(point.Y) && Math.Abs(point.X) <= 1_000_000 && Math.Abs(point.Y) <= 1_000_000;

    private static string CharacterLabel(MetaDataComponent meta)
    {
        var name = meta.EntityName;
        // Keep the current native character's name, not session.Name.
        // Enumerate complete Unicode scalars (invalid surrogate input becomes
        // replacement text), reject control characters, bound UI text to 128.
        var clean = new StringBuilder(Math.Min(name.Length, 128));
        foreach (var rune in name.EnumerateRunes())
        {
            if (Rune.IsControl(rune) || rune == Rune.ReplacementChar)
                continue;
            if (clean.Length + rune.Utf16SequenceLength > 128)
                break;
            clean.Append(rune.ToString());
        }
        var label = clean.ToString();
        return string.IsNullOrWhiteSpace(label) ? "Unnamed attached entity" : label;
    }

    private static LivePlayer Unplaced(string id, string name) =>
        new(id, name, "unplaced", null, null, null, null, null, null);

    private List<LivePlayer> CapturePlayers(out int connected, out int unplaced)
    {
        var result = new List<LivePlayer>();
        var seen = new HashSet<EntityUid>();
        connected = 0;
        unplaced = 0;

        // NetworkedSessions is the real server player manager's current remote
        // session list, not a world-entity census (NPCs are not players).
        foreach (var session in _telemetryPlayerManager.NetworkedSessions)
        {
            if (session.ClientSide || session.Status == SessionStatus.Disconnected)
                continue;
            var ordinal = ++connected;
            // An opaque snapshot-local ordinal represents exactly one real
            // unattached session, not a fabricated character identity or location.
            var opaque = "session-" + NumberId(ordinal);
            if (session.AttachedEntity is not { } uid || !uid.IsValid() || !Exists(uid) ||
                TerminatingOrDeleted(uid) || EntityManager.IsQueuedForDeletion(uid) || !seen.Add(uid))
            {
                result.Add(Unplaced(opaque, "Unattached session"));
                unplaced++;
                continue;
            }

            var id = NumberId(uid.Id);
            var name = TryComp(uid, out MetaDataComponent? meta)
                ? CharacterLabel(meta) : "Unnamed attached entity";
            if (!TryComp(uid, out TransformComponent? xform) || xform.MapID == MapId.Nullspace ||
                xform.MapID.IsClientSide)
            {
                result.Add(Unplaced(id, name));
                unplaced++;
                continue;
            }

            var world = _telemetryPlayerTransform.GetWorldPosition(xform);
            if (!Finite(world))
            {
                result.Add(Unplaced(id, name));
                unplaced++;
                continue;
            }

            var mapId = NumberId((int)xform.MapID);
            if (xform.GridUid is not { } gridUid)
            {
                // Map-world coordinates are valid even when walking in space;
                // no grid identity or local coordinate is guessed.
                result.Add(new LivePlayer(id, name, "placed", mapId, null,
                    world.X, world.Y, "map", null));
                continue;
            }
            if (!gridUid.IsValid() || !Exists(gridUid) || TerminatingOrDeleted(gridUid) ||
                EntityManager.IsQueuedForDeletion(gridUid) ||
                !TryComp(gridUid, out TransformComponent? gridXform) || gridXform.MapID != xform.MapID ||
                !TryComp<MapGridComponent>(gridUid, out var grid) || grid.TileSize is < 1 or > 64)
            {
                result.Add(Unplaced(id, name));
                unplaced++;
                continue;
            }

            // Native inverse-world transform maps a point to the actual grid,
            // even for nested entities or rotated/moving shuttle grids.
            var local = _telemetryPlayerTransform.ToCoordinates(
                (gridUid, gridXform), new MapCoordinates(world, xform.MapID));
            if (local.EntityId != gridUid || !Finite(local.Position))
            {
                result.Add(Unplaced(id, name));
                unplaced++;
                continue;
            }

            // Grid-local length units, not tile indices: a renderer divides
            // by the exact native grid tile_size to overlay a tile-run map.
            result.Add(new LivePlayer(id, name, "placed", mapId, NumberId(gridUid.Id),
                local.Position.X, local.Position.Y, "grid", (int)grid.TileSize));
        }
        return result;
    }

    // Exact wire object shared by publisher and native integration fixture.
    // Internal means no public command, endpoint, or permission bypass. Capturing
    // it does not publish, change game state or require a physical data root.
    internal object CaptureNativeSnapshot()
    {
        var maps = CaptureMaps();
        var legend = CaptureTileLegend();
        var players = CapturePlayers(out var connected, out var unplaced);

        return new
        {
            schema = "station-console-live.v1",
            generated_at_utc = DateTimeOffset.UtcNow.ToString("O", CultureInfo.InvariantCulture),
            pid = Environment.ProcessId,
            coordinate_space = "grid-local-units-or-map-world",
            maps,
            maps_truncated = _telemetryMapsTruncated,
            legend,
            players,
            connected_sessions = connected,
            unplaced_players = unplaced,
        };
    }

    private void PublishNativeSnapshot()
    {
        if (!OperatingSystem.IsLinux())
            return;

        // Native server user-data root is supplied by its actual ResourceManager,
        // including the server's --data-dir. A virtual/no-root provider cannot
        // guarantee a private atomic file, so do not fall back to cwd or home.
        var nativeRoot = _telemetryResources.UserData.RootDir;
        if (string.IsNullOrWhiteSpace(nativeRoot) || !Path.IsPathRooted(nativeRoot))
            throw new InvalidOperationException("Physical server user-data root unavailable.");

        var root = Path.TrimEndingDirectorySeparator(Path.GetFullPath(nativeRoot));
        if (!Directory.Exists(root) || root == Path.GetPathRoot(root))
            throw new InvalidOperationException("Physical server user-data root unavailable.");

        var snapshot = CaptureNativeSnapshot();

        // Exclusive private temp in the same directory as destination.
        // Linux rename replaces the complete snapshot atomically; unsupported
        // filesystems/errors leave the previous file untouched. This is a
        // transient monitor snapshot, not a save or a retained transaction.
        var final = Path.Combine(root, FileName);
        var temp = Path.Combine(root,
            $".station-console-live.{Environment.ProcessId}.{Guid.NewGuid():N}.tmp");
        var created = false;
        try
        {
            using (var stream = new FileStream(temp, new FileStreamOptions
            {
                Mode = FileMode.CreateNew,
                Access = FileAccess.Write,
                Share = FileShare.None,
                UnixCreateMode = UnixFileMode.UserRead | UnixFileMode.UserWrite,
            }))
            {
                created = true;
                var actualMode = File.GetUnixFileMode(temp);
                if ((actualMode & ~(UnixFileMode.UserRead | UnixFileMode.UserWrite)) != 0)
                    throw new InvalidOperationException("User-data provider did not retain private telemetry mode.");
                JsonSerializer.Serialize(stream, snapshot);
                if (stream.Length <= 0 || stream.Length > MaximumSnapshotBytes)
                    throw new InvalidOperationException("Telemetry snapshot exceeds publication bounds.");
            }
            File.Move(temp, final, overwrite: true);
            created = false;
        }
        finally
        {
            if (created)
            {
                // Delete only this exclusive temporary file, never a retained
                // snapshot from a different process or owner.
                try { File.Delete(temp); }
                catch (IOException) { }
                catch (UnauthorizedAccessException) { }
            }
        }
    }
}
