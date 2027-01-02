#nullable enable
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Text.Json;
using Content.Server.Chat.Managers;
using Content.Server.GameTicking;
using Robust.Server.Player;
using Robust.Shared.ContentPack;
using Robust.Shared.Enums;
using Robust.Shared.GameObjects;
using Robust.Shared.IoC;
using Robust.Shared.Map;
using Robust.Shared.Network;
using Robust.Shared.Timing;

namespace Content.Server._AsterReach.Telemetry;

/// <summary>
/// Explicit opt-in owner-local station console operations. Only typed actions;
/// never arbitrary console lines, shell commands, persistent-map resets, or
/// a public endpoint. The server's own process reads a private data mailbox.
/// </summary>
public sealed class StationConsoleOperatorSystem : EntitySystem
{
    [Dependency] private readonly IResourceManager _resources = default!;
    [Dependency] private readonly IGameTiming _timing = default!;
    [Dependency] private readonly GameTicker _ticker = default!;
    [Dependency] private readonly IChatManager _chat = default!;
    [Dependency] private readonly IPlayerManager _players = default!;

    private const string Schema = "station-console-operator.v1";
    private const string DirectoryName = ".station-console-operator";
    private const int MaxRequestBytes = 8192;
    private const int RequestLimit = 8192;
    private const string RequestFile = "request.json";
    private const string ResponseFile = "response.json";
    private const string StatusFile = "status.json";
    private const string ClaimedFile = "processing.json";
    private static readonly TimeSpan Interval = TimeSpan.FromSeconds(1);
    private static readonly TimeSpan Freshness = TimeSpan.FromSeconds(30);
    private const UnixFileMode PrivateDirectory = UnixFileMode.UserRead | UnixFileMode.UserWrite | UnixFileMode.UserExecute;
    private const UnixFileMode PrivateFile = UnixFileMode.UserRead | UnixFileMode.UserWrite;

    private readonly string _bootNonce = Guid.NewGuid().ToString("N");
    private readonly HashSet<Guid> _processed = new();
    private TimeSpan _next;
    private TimeSpan? _tickSampleReal;
    private uint _tickSample;
    private double? _observedTicksPerSecond;
    private bool _enabled;
    private bool _held;
    private bool _loggedHeld;

    public override void Initialize()
    {
        base.Initialize();
        _enabled = OperatingSystem.IsLinux() &&
            Environment.GetEnvironmentVariable("ASTER_REACH_STATION_CONSOLE_OPERATOR") == "1";
    }

    public override void Update(float frameTime)
    {
        base.Update(frameTime);
        if (!_enabled || _timing.RealTime < _next)
            return;
        _next = _timing.RealTime + Interval;
        try
        {
            var root = PrivateMailbox();
            SampleTicks();
            // A claimed file left by crash/failure is never silently replayed.
            // Retain the actual request for diagnosis and advertise the hold.
            if (ExistsPath(Path.Combine(root, ClaimedFile)))
                _held = true;
            WriteJson(root, StatusFile, CurrentStatus());
            if (!_held)
                ProcessOne(root);
            _loggedHeld = false;
        }
        catch (Exception ex)
        {
            // Preserve a claimed request and any previous complete status on I/O
            // failure. Do not terminate the running game or retry an uncertain effect.
            if (!_loggedHeld)
                Log.Warning($"Local station operator mailbox held: {ex.GetType().Name}");
            _loggedHeld = true;
        }
    }

    private static string UtcNow() => DateTimeOffset.UtcNow.ToString("O", CultureInfo.InvariantCulture);
    private static string? MapNumber(MapId map) => map == MapId.Nullspace || map.IsClientSide
        ? null : ((int)map).ToString(CultureInfo.InvariantCulture);

    private void SampleTicks()
    {
        var now = _timing.RealTime;
        var tick = _timing.CurTick.Value;
        _observedTicksPerSecond = null;
        if (_tickSampleReal is { } previous)
        {
            var seconds = (now - previous).TotalSeconds;
            if (seconds > 0 && seconds <= 10 && tick >= _tickSample)
                _observedTicksPerSecond = (tick - _tickSample) / seconds;
        }
        _tickSampleReal = now;
        _tickSample = tick;
    }

    private object CurrentStatus() => new
    {
        schema = Schema,
        pid = Environment.ProcessId,
        boot_nonce = _bootNonce,
        generated_at_utc = UtcNow(),
        round_id = _ticker.RoundId,
        run_level = _ticker.RunLevel.ToString(),
        default_map_id = MapNumber(_ticker.DefaultMap),
        lobby_paused = _ticker.RunLevel == GameRunLevel.PreRoundLobby ? (bool?)_ticker.Paused : null,
        founder_admission_held = _ticker.FounderRoundAdmissionHeld,
        target_ticks_per_second = _timing.TickRate,
        observed_ticks_per_second = _observedTicksPerSecond,
        request_held = _held,
        capabilities = new[] { "status", "announce", "pause-lobby", "resume-lobby", "kick" },
        unavailable = new Dictionary<string, string>
        {
            ["end-round"] = "Persistent shift close requires an independently qualified owner continuity path.",
            ["restart-round"] = "Immediate native restart can clear the world; no persistent-save reset is exposed.",
            ["pause-round"] = "Full simulation pause cannot service this in-simulation mailbox; only lobby countdown is supported.",
        },
    };

    private string PrivateMailbox()
    {
        if (!OperatingSystem.IsLinux())
            throw new PlatformNotSupportedException();
        var nativeRoot = _resources.UserData.RootDir;
        if (string.IsNullOrWhiteSpace(nativeRoot) || !Path.IsPathRooted(nativeRoot))
            throw new InvalidOperationException("Native data root unavailable.");
        var root = Path.TrimEndingDirectorySeparator(Path.GetFullPath(nativeRoot));
        if (root == Path.GetPathRoot(root) || !Directory.Exists(root))
            throw new InvalidOperationException("Native data root unavailable.");

        // No alternate root, symlink, or shared-writable ancestor. Root's ordinary
        // user data can be readable elsewhere, but cannot be replaceable by others.
        for (DirectoryInfo? ancestor = new DirectoryInfo(root); ancestor != null; ancestor = ancestor.Parent)
        {
            if (ancestor.LinkTarget != null ||
                (File.GetUnixFileMode(ancestor.FullName) & (UnixFileMode.GroupWrite | UnixFileMode.OtherWrite)) != 0)
                throw new InvalidOperationException("Native data root is shared-writable or linked.");
        }

        var dir = Path.Combine(root, DirectoryName);
        Directory.CreateDirectory(dir, PrivateDirectory);
        if (new DirectoryInfo(dir).LinkTarget != null || File.GetUnixFileMode(dir) != PrivateDirectory)
            throw new InvalidOperationException("Owner operator mailbox is not private.");
        return dir;
    }

    private static bool ExistsPath(string path) =>
        File.Exists(path) || Directory.Exists(path) || new FileInfo(path).LinkTarget != null;

    private static void RequirePrivateFile(string path)
    {
        if (!File.Exists(path) || new FileInfo(path).LinkTarget != null ||
            File.GetUnixFileMode(path) != PrivateFile)
            throw new InvalidOperationException("Operator message is not a private regular file.");
    }

    private static void WriteJson(string root, string name, object value)
    {
        var final = Path.Combine(root, name);
        if (ExistsPath(final))
            RequirePrivateFile(final);
        var temp = Path.Combine(root, $".{name}.{Guid.NewGuid():N}.tmp");
        bool created = false;
        try
        {
            using (var file = new FileStream(temp, new FileStreamOptions
            {
                Mode = FileMode.CreateNew, Access = FileAccess.Write,
                Share = FileShare.None, UnixCreateMode = PrivateFile,
            }))
            {
                created = true;
                RequirePrivateFile(temp);
                JsonSerializer.Serialize(file, value);
                file.Flush(flushToDisk: true);
            }
            File.Move(temp, final, overwrite: true);
            created = false;
        }
        finally
        {
            if (created)
            {
                try { File.Delete(temp); }
                catch (IOException) { }
                catch (UnauthorizedAccessException) { }
            }
        }
    }

    private sealed record Request(Guid id, string operation, string? message, bool confirm, Guid? accountId);

    private Request ParseRequest(JsonElement root)
    {
        if (root.ValueKind != JsonValueKind.Object)
            throw new FormatException();
        var keys = new HashSet<string>(StringComparer.Ordinal);
        foreach (var prop in root.EnumerateObject())
        {
            if (!keys.Add(prop.Name) || prop.Name is not
                ("schema" or "pid" or "boot_nonce" or "request_id" or "issued_at_utc" or
                 "operation" or "message" or "confirm" or "account_id"))
                throw new FormatException();
        }

        if (root.GetProperty("schema").GetString() != Schema ||
            root.GetProperty("pid").GetInt32() != Environment.ProcessId ||
            root.GetProperty("boot_nonce").GetString() != _bootNonce ||
            !Guid.TryParseExact(root.GetProperty("request_id").GetString(), "D", out var id) ||
            id == Guid.Empty ||
            !DateTimeOffset.TryParseExact(root.GetProperty("issued_at_utc").GetString(),
                new[] { "O", "yyyy-MM-dd'T'HH:mm:ss.FFFFFFFzzz", "yyyy-MM-dd'T'HH:mm:sszzz" },
                CultureInfo.InvariantCulture, DateTimeStyles.None, out var issued) || issued.Offset != TimeSpan.Zero)
            throw new FormatException();
        var age = DateTimeOffset.UtcNow - issued;
        if (age < TimeSpan.FromSeconds(-3) || age > Freshness)
            throw new FormatException();

        var operation = root.GetProperty("operation").GetString() ?? throw new FormatException();
        if (operation.Length is < 1 or > 32)
            throw new FormatException();
        var message = root.TryGetProperty("message", out var text) ? text.GetString() : null;
        var confirm = root.TryGetProperty("confirm", out var yes) && yes.GetBoolean();
        Guid? accountId = null;
        if (root.TryGetProperty("account_id", out var account))
        {
            if (account.ValueKind != JsonValueKind.String ||
                !Guid.TryParseExact(account.GetString(), "D", out var parsed) || parsed == Guid.Empty)
                throw new FormatException();
            accountId = parsed;
        }
        return new Request(id, operation, message, confirm, accountId);
    }

    private void ProcessOne(string root)
    {
        var incoming = Path.Combine(root, RequestFile);
        if (!ExistsPath(incoming))
            return;
        // Atomic custody transfer, same private directory. A prior claim cannot
        // be replaced. This system is the only native consumer.
        var claimed = Path.Combine(root, ClaimedFile);
        RequirePrivateFile(incoming);
        File.Move(incoming, claimed, overwrite: false);
        _held = true;
        Request request;
        try
        {
            RequirePrivateFile(claimed);
            var length = new FileInfo(claimed).Length;
            if (length is <= 0 or > MaxRequestBytes)
                throw new FormatException();
            using var stream = File.OpenRead(claimed);
            var bytes = new byte[(int)length];
            stream.ReadExactly(bytes);
            if (stream.ReadByte() != -1)
                throw new FormatException();
            using var doc = JsonDocument.Parse(bytes, new JsonDocumentOptions { MaxDepth = 4 });
            request = ParseRequest(doc.RootElement);
        }
        catch (Exception)
        {
            // Untrusted/malformed request has no safe response correlation.
            // Retain it, never perform work or silently consume it.
            return;
        }

        string status;
        string detail;
        if (_processed.Contains(request.id))
        {
            status = "rejected";
            detail = "Request ID was already consumed; no effect was repeated.";
        }
        else if (_processed.Count >= RequestLimit)
        {
            status = "rejected";
            detail = "Process request history full; no unsafe ID eviction.";
        }
        else
        {
            // Mark consumed before the irreversible dispatch. A failed receipt
            // leaves processing.json in place; the next launch has a new nonce.
            _processed.Add(request.id);
            try { (status, detail) = Execute(request); }
            catch (Exception ex)
            {
                status = "error";
                detail = "Native action failed or effect is uncertain; do not replay: " + ex.GetType().Name;
            }
        }

        WriteJson(root, ResponseFile, new
        {
            schema = Schema,
            pid = Environment.ProcessId,
            boot_nonce = _bootNonce,
            request_id = request.id.ToString("D"),
            generated_at_utc = UtcNow(),
            operation = request.operation,
            account_id = request.operation == "kick" ? request.accountId?.ToString("D") : null,
            status,
            detail,
            round_id = _ticker.RoundId,
            run_level = _ticker.RunLevel.ToString(),
            lobby_paused = _ticker.RunLevel == GameRunLevel.PreRoundLobby ? (bool?)_ticker.Paused : null,
        });
        File.Delete(claimed);
        _held = false;
    }

    private (string Status, string Detail) Execute(Request request)
    {
        if (request.operation != "kick" && request.accountId != null)
            return ("rejected", "Account ID is accepted only for an exact typed kick operation.");
        switch (request.operation)
        {
            case "kick":
                return KickExactSession(request);
            case "status":
                return ("applied", "Native round state read.");
            case "announce":
                if (!ValidMessage(request.message))
                    return ("rejected", "Announcement must be 1–512 characters, single-line and control-free.");
                _chat.DispatchServerAnnouncement(request.message!);
                return ("dispatched", "Native server announcement dispatched; client delivery is not acknowledged.");
            case "pause-lobby":
            case "resume-lobby":
                if (_ticker.RunLevel != GameRunLevel.PreRoundLobby || _ticker.FounderRoundAdmissionHeld)
                    return ("rejected", "Only an unheld native pre-round lobby countdown may be paused/resumed.");
                var desired = request.operation == "pause-lobby";
                _ticker.PauseStart(desired);
                return _ticker.RunLevel == GameRunLevel.PreRoundLobby && _ticker.Paused == desired
                    ? ("applied", "Actual native lobby countdown pause state verified.")
                    : ("error", "Native pause state did not match the request.");
            case "end-round":
            case "restart-round":
            case "pause-round":
                return ("rejected", request.confirm
                    ? "Native persistent close/restart or full simulation pause is not supported by this mailbox."
                    : "Explicit owner confirmation and qualified native continuity are required.");
            default:
                return ("rejected", "Unsupported typed operation.");
        }
    }

    // This uses the same native INetChannel.Disconnect operation as the
    // server's own BanManager. It creates no ban and changes no access policy.
    private (string Status, string Detail) KickExactSession(Request request)
    {
        if (!request.confirm || request.accountId is not { } account || !ValidMessage(request.message))
            return ("rejected", "Kick requires explicit confirmation, exact account UUID and a 1–512 character plain-text reason.");

        var user = new NetUserId(account);
        if (!_players.TryGetSessionById(user, out var session) ||
            session.UserId != user || session.ClientSide ||
            session.Status == SessionStatus.Disconnected ||
            session.Channel is not { } channel || channel.UserId != user || !channel.IsConnected)
            return ("rejected", "Exact account has no current connected native session.");

        // Reconcile with the actual networked session census. Never use names,
        // entity IDs, or a stale row; duplicate/ambiguous identity fails closed.
        var matches = 0;
        foreach (var item in _players.NetworkedSessions)
        {
            if (item.UserId != user || item.ClientSide || item.Status == SessionStatus.Disconnected)
                continue;
            if (!ReferenceEquals(item, session) || !ReferenceEquals(item.Channel, channel))
                return ("rejected", "Account session changed or is ambiguous; no kick dispatched.");
            matches++;
        }
        if (matches != 1 || !channel.IsConnected ||
            !_players.TryGetSessionById(user, out var current) || !ReferenceEquals(current, session) ||
            !ReferenceEquals(session.Channel, channel))
            return ("rejected", "Exact connected account session could not be reconciled.");

        channel.Disconnect(request.message!);
        // This private receipt proves only what this process directly observes.
        // A request can dispatch asynchronously; no client receipt or subsequent
        // persistent leave/return state is inferred, and no automatic retry.
        Log.Info($"Local station console kick dispatched; request {request.id:D}");
        return !channel.IsConnected
            ? ("applied", "Exact native channel reports disconnected; client receipt and session cleanup were not verified.")
            : ("dispatched", "Exact native channel disconnect requested; no immediate disconnection readback.");
    }

    private static bool ValidMessage(string? text)
    {
        if (string.IsNullOrWhiteSpace(text) || text.Length > 512)
            return false;
        foreach (var scalar in text.EnumerateRunes())
            if (Rune.IsControl(scalar) || Rune.ReplacementChar == scalar)
                return false;
        return true;
    }
}
