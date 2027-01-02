using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using Content.Server.Administration;
using Content.Server.Administration.Managers;
using Content.Server.Database;
using Content.Server.Players.Whitelist;
using Content.Shared.CCVar;
using Content.Shared.Database;
using Microsoft.Win32.SafeHandles;
using Robust.Shared.Configuration;
using Robust.Shared.ContentPack;
using Robust.Shared.GameObjects;
using Robust.Shared.IoC;
using Robust.Shared.Network;

namespace Content.Server._AsterReach.Telemetry;

/// <summary>
/// Opt-in, owner-local Linux control protocol. No console command execution,
/// external listener, raw database connection, IP/HWID selectors or arbitrary paths.
/// </summary>
public sealed partial class StationConsoleAccessControlSystem : EntitySystem
{
    [Dependency] private readonly IResourceManager _resources = default!;
    [Dependency] private readonly IServerDbManager _db = default!;
    [Dependency] private readonly IPlayerLocator _locator = default!;
    [Dependency] private readonly WhitelistManager _whitelist = default!;
    [Dependency] private readonly IBanManager _ban = default!;
    [Dependency] private readonly IConfigurationManager _cfg = default!;

    private const string RequestName = "station-console-access-request.json";
    private const string ResponseName = "station-console-access-response.json";
    private const string ReadyName = "station-console-access-ready.json";
    private const int MaxRequestBytes = 8192;
    private const int MaxResponseBytes = 2 * 1024 * 1024;
    private const int MaxRequestsPerProcess = 4096;
    private readonly string _instanceId = Guid.NewGuid().ToString("N");
    private readonly HashSet<Guid> _consumed = new();
    private string? _directory;
    private float _poll;
    private bool _busy;

    public override void Initialize()
    {
        base.Initialize();
        if (Environment.GetEnvironmentVariable("ASTER_REACH_STATION_CONSOLE_ADMIN") != "1" ||
            !OperatingSystem.IsLinux())
            return;
        try
        {
            var configured = Environment.GetEnvironmentVariable("ASTER_REACH_STATION_CONSOLE_ADMIN_DIR");
            var nativeRoot = _resources.UserData.RootDir;
            if (string.IsNullOrWhiteSpace(configured) || string.IsNullOrWhiteSpace(nativeRoot) ||
                !Path.IsPathFullyQualified(configured) || !Path.IsPathFullyQualified(nativeRoot) ||
                Path.GetFullPath(nativeRoot) == Path.GetPathRoot(nativeRoot))
                return;
            var expected = Path.GetFullPath(Path.Combine(nativeRoot, ".station-console-admin"));
            if (Path.GetFullPath(configured) != expected)
                return;
            using var dir = OpenPrivateDirectory(expected);
            Publish(dir, ReadyName, new
            {
                schema = "station-console-access-ready.v1",
                pid = Environment.ProcessId,
                instance_id = _instanceId,
                generated_at_utc = Stamp(),
            });
            _directory = expected;
        }
        catch (Exception)
        {
            // Missing private mode/ownership/unsupported libc means disabled,
            // never falling back to an untrusted control path.
            _directory = null;
        }
    }

    public override void Update(float frameTime)
    {
        base.Update(frameTime);
        if (_directory == null || _busy)
            return;
        _poll += frameTime;
        if (_poll < 0.25f)
            return;
        _poll = 0;
        _busy = true;
        _ = ProcessOneAsync(_directory);
    }

    private async Task ProcessOneAsync(string directory)
    {
        Request? request = null;
        try
        {
            using var dir = OpenPrivateDirectory(directory);
            var raw = ClaimRequest(dir);
            if (raw == null)
                return;
            request = Parse(raw);
            if (request.Pid != Environment.ProcessId || request.Instance != _instanceId ||
                request.At > DateTimeOffset.UtcNow.AddSeconds(2) ||
                request.At < DateTimeOffset.UtcNow.AddSeconds(-30))
                return;

            // No request is auto-replayed, even after an interrupted native
            // mutation or failed response publication. A new ID is required.
            if (_consumed.Count >= MaxRequestsPerProcess || !_consumed.Add(request.Id))
            {
                PublishResponse(dir, request, false, "Request ID reused or process request budget exhausted.", null);
                return;
            }

            object? mutation = null;
            if (request.Operation != "list")
                mutation = await MutateAsync(request);
            var result = await ReadPageAsync(request, mutation);
            PublishResponse(dir, request, true, null, result);
        }
        catch (Exception)
        {
            // Never include raw exception, username, selector or filesystem detail.
            // Native mutation can have succeeded before a subsequent read failed.
            // Return indeterminate; do not invite automated retry.
            if (request != null && request.Pid == Environment.ProcessId && request.Instance == _instanceId)
            {
                try
                {
                    using var dir = OpenPrivateDirectory(directory);
                    PublishResponse(dir, request, false,
                        "Native operation or readback failed; outcome unconfirmed. Refresh before a new request.", null);
                }
                catch (Exception) { }
            }
        }
        finally
        {
            _busy = false;
        }
    }

    private static string Stamp() => DateTimeOffset.UtcNow.ToString("O", CultureInfo.InvariantCulture);

    private sealed record Request(int Pid, string Instance, Guid Id, string WireId, DateTimeOffset At,
        string Operation, string? Target, string? Reason, int? Duration, int WhiteOffset,
        int BlackOffset, int BanOffset, int Limit);

    private static Request Parse(byte[] raw)
    {
        using var document = JsonDocument.Parse(raw, new JsonDocumentOptions { MaxDepth = 4 });
        var root = document.RootElement;
        if (root.ValueKind != JsonValueKind.Object)
            throw new InvalidDataException();
        var allowed = new HashSet<string>(StringComparer.Ordinal)
        {
            "schema", "pid", "instance_id", "request_id", "generated_at_utc", "operation",
            "target", "reason", "duration_minutes", "whitelist_offset", "blacklist_offset",
            "ban_offset", "limit",
        };
        foreach (var property in root.EnumerateObject())
            if (!allowed.Remove(property.Name))
                throw new InvalidDataException(); // unknown or duplicate JSON keys
        string Required(string key) => root.GetProperty(key).GetString() ?? throw new InvalidDataException();
        string? Optional(string key) => root.TryGetProperty(key, out var value) &&
            value.ValueKind != JsonValueKind.Null ? value.GetString() : null;
        int Int(string key, int fallback) => root.TryGetProperty(key, out var value)
            ? value.GetInt32() : fallback;
        if (Required("schema") != "station-console-access-request.v1")
            throw new InvalidDataException();
        var id = Required("request_id");
        if (!(Guid.TryParseExact(id, "D", out var parsed) || Guid.TryParseExact(id, "N", out parsed)) ||
            parsed == Guid.Empty)
            throw new InvalidDataException();
        var instance = Required("instance_id");
        if (!Guid.TryParseExact(instance, "N", out _) ||
            !DateTimeOffset.TryParse(Required("generated_at_utc"), CultureInfo.InvariantCulture,
                DateTimeStyles.None, out var at) || at.Offset != TimeSpan.Zero)
            throw new InvalidDataException();
        var operation = Required("operation");
        if (operation is not ("list" or "whitelist_add" or "whitelist_remove" or "blacklist_add" or
            "blacklist_remove" or "ban" or "unban" or "whitelist_enable" or "whitelist_disable"))
            throw new InvalidDataException();
        var target = Optional("target");
        var reason = Optional("reason");
        int? duration = root.TryGetProperty("duration_minutes", out var minutes) &&
            minutes.ValueKind != JsonValueKind.Null ? minutes.GetInt32() : null;
        var white = Int("whitelist_offset", 0);
        var black = Int("blacklist_offset", 0);
        var ban = Int("ban_offset", 0);
        var limit = Int("limit", 128);
        if (white is < 0 or > 1_000_000 || black is < 0 or > 1_000_000 ||
            ban is < 0 or > 1_000_000 || limit is < 1 or > 256 ||
            duration is < 1 or > 525600 ||
            (target != null && (target.Length > 128 || Clean(target, 128) != target)) ||
            (reason != null && (reason.Length > 512 || Clean(reason, 512) != reason)))
            throw new InvalidDataException();
        if (operation == "list")
        {
            if (reason != null || duration != null || (target != null && string.IsNullOrWhiteSpace(target)))
                throw new InvalidDataException();
        }
        else if (operation is "whitelist_enable" or "whitelist_disable")
        {
            if (target != null || reason != null || duration != null)
                throw new InvalidDataException();
        }
        else if (string.IsNullOrWhiteSpace(target) ||
            (operation == "ban" && string.IsNullOrWhiteSpace(reason)) ||
            (operation != "ban" && (reason != null || duration != null)))
        {
            throw new InvalidDataException();
        }
        return new Request(root.GetProperty("pid").GetInt32(), instance, parsed, id, at,
            operation, target, reason, duration, white, black, ban, limit);
    }

    private static string Clean(string input, int limit)
    {
        var text = new StringBuilder(Math.Min(input.Length, limit));
        foreach (var rune in input.EnumerateRunes())
        {
            if (Rune.IsControl(rune) || rune == Rune.ReplacementChar)
                continue;
            if (text.Length + rune.Utf16SequenceLength > limit)
                break;
            text.Append(rune.ToString());
        }
        return text.ToString();
    }

    private async Task<object> MutateAsync(Request request)
    {
        if (request.Operation is "whitelist_enable" or "whitelist_disable")
        {
            var enabled = request.Operation == "whitelist_enable";
            var changed = _cfg.GetCVar(CCVars.WhitelistEnabled) != enabled;
            if (changed)
                _cfg.SetCVar(CCVars.WhitelistEnabled, enabled);
            if (_cfg.GetCVar(CCVars.WhitelistEnabled) != enabled)
                throw new InvalidOperationException();
            return Mutation(request, CCVars.WhitelistEnabled.Name, changed, changed ? "applied-runtime-only" : "already-in-state");
        }
        if (request.Operation == "unban")
        {
            if (!int.TryParse(request.Target, NumberStyles.None, CultureInfo.InvariantCulture, out var banId) || banId <= 0)
                throw new InvalidDataException();
            var ban = await _db.GetBanAsync(banId);
            if (ban == null || ban.Type != BanType.Server)
                throw new InvalidDataException();
            var changed = ban.Unban == null;
            if (changed)
                await _db.AddUnbanAsync(new UnbanDef(banId, null, DateTimeOffset.UtcNow));
            var observed = await _db.GetBanAsync(banId);
            if (observed == null || observed.Type != BanType.Server || observed.Unban == null)
                throw new InvalidOperationException();
            return Mutation(request, banId.ToString(CultureInfo.InvariantCulture), changed, changed ? "applied" : "already-in-state");
        }

        // Use the native locator and exact account identity. Native lookup may
        // query the configured auth service, but only when this owner explicitly
        // requests a target. No external addresses/hardware IDs are collected.
        var located = await _locator.LookupIdByNameOrIdAsync(request.Target!);
        if (located == null)
            throw new InvalidDataException();
        var user = located.UserId;
        bool changedMembership;
        if (request.Operation is "whitelist_add" or "whitelist_remove")
        {
            var enabled = request.Operation == "whitelist_add";
            changedMembership = await _db.GetWhitelistStatusAsync(user) != enabled;
            await _whitelist.SetStationConsoleWhitelistAsync(user, enabled);
            if (await _db.GetWhitelistStatusAsync(user) != enabled)
                throw new InvalidOperationException();
        }
        else if (request.Operation is "blacklist_add" or "blacklist_remove")
        {
            var enabled = request.Operation == "blacklist_add";
            changedMembership = await _db.GetBlacklistStatusAsync(user) != enabled;
            if (changedMembership)
            {
                if (enabled)
                    await _db.AddToBlacklistAsync(user);
                else
                    await _db.RemoveFromBlacklistAsync(user);
            }
            if (await _db.GetBlacklistStatusAsync(user) != enabled)
                throw new InvalidOperationException();
        }
        else if (request.Operation == "ban")
        {
            var info = new CreateServerBanInfo(request.Reason!);
            info.AddUser(user, located.Username);
            if (request.Duration is { } duration)
                info.WithMinutes(duration);
            var saved = await _ban.CreateStationConsoleServerBanAsync(info);
            if (saved.Id is not { } banId)
                throw new InvalidOperationException();
            var result = await _db.GetBanAsync(banId);
            if (result == null || result.Type != BanType.Server ||
                !result.UserIds.Contains(user) || result.Unban != null ||
                result.Reason != request.Reason || result.UserIds.Length != 1 ||
                result.Addresses.Length != 0 || result.HWIds.Length != 0 ||
                (request.Duration == null) != (result.ExpirationTime == null) ||
                (request.Duration is { } requestedMinutes && result.ExpirationTime is { } expiry &&
                 Math.Abs((expiry - result.BanTime).TotalMinutes - requestedMinutes) > 0.1))
                throw new InvalidOperationException();
            return Mutation(request, banId.ToString(CultureInfo.InvariantCulture), true, "applied");
        }
        else
            throw new InvalidDataException();
        return Mutation(request, user.ToString(), changedMembership, changedMembership ? "applied" : "already-in-state");
    }

    private static object Mutation(Request request, string nativeId, bool changed, string outcome) =>
        new { operation = request.Operation, requested_target = request.Target, verified = true,
            native_id = nativeId, changed, outcome };

    private static string Label(string? value, string fallback)
    {
        var clean = Clean(value ?? fallback, 128);
        return clean.Length == 0 ? fallback : clean;
    }

    private static object UserRow(StationConsoleAccessListRow row) =>
        new { id = row.Id.ToString("D"), name = Label(row.Name, row.Id.ToString("D")) };

    private async Task<object> ReadPageAsync(Request request, object? mutation)
    {
        Guid? account = null;
        if (request.Operation == "list" && request.Target is { } lookup)
        {
            if (Guid.TryParse(lookup, out var uuid))
            {
                if (uuid == Guid.Empty)
                    throw new InvalidDataException();
                account = uuid;
            }
            else
            {
                var located = await _locator.LookupIdByNameAsync(lookup);
                if (located == null)
                    throw new InvalidDataException();
                account = located.UserId.UserId;
            }
        }
        // Filter before pagination in the native DB; never present a client
        // filter of one arbitrary global page as a complete account lookup.
        var white = await _db.GetStationConsoleAccessListAsync(false, request.WhiteOffset, request.Limit, account);
        var black = await _db.GetStationConsoleAccessListAsync(true, request.BlackOffset, request.Limit, account);
        var bans = await _db.GetStationConsoleServerBansAsync(request.BanOffset, request.Limit, account);
        var now = DateTime.UtcNow;
        int? Next(int offset, int count) => count > request.Limit ? offset + request.Limit : null;
        return new
        {
            whitelist_enabled = _cfg.GetCVar(CCVars.WhitelistEnabled),
            lookup_user_id = account?.ToString("D"),
            whitelist = white.Take(request.Limit).Select(UserRow).ToArray(),
            blacklist = black.Take(request.Limit).Select(UserRow).ToArray(),
            bans = bans.Take(request.Limit).Select(b => new
            {
                id = b.Id.ToString(CultureInfo.InvariantCulture),
                name = b.Users.Length == 0 ? "Non-account selector (redacted)" :
                    Label(string.Join(", ", b.Users.Take(3).Select(u => u.Name ?? u.Id.ToString("D"))), "Account selector"),
                reason = Clean(b.Reason, 512),
                expires = b.Expires is { } e ? DateTime.SpecifyKind(e, DateTimeKind.Utc).ToString("O", CultureInfo.InvariantCulture) : null,
                active = !b.Pardoned && (b.Expires == null || b.Expires > now),
                users = b.Users.Take(3).Select(UserRow).ToArray(),
                users_truncated = b.UsersTruncated || b.Users.Length > 3,
            }).ToArray(),
            whitelist_complete = request.WhiteOffset == 0 && white.Count <= request.Limit,
            blacklist_complete = request.BlackOffset == 0 && black.Count <= request.Limit,
            bans_complete = request.BanOffset == 0 && bans.Count <= request.Limit,
            next_whitelist_offset = Next(request.WhiteOffset, white.Count),
            next_blacklist_offset = Next(request.BlackOffset, black.Count),
            next_ban_offset = Next(request.BanOffset, bans.Count),
            mutation,
        };
    }

    private void PublishResponse(SafeFileHandle dir, Request request, bool ok, string? error, object? result)
    {
        Publish(dir, ResponseName, new
        {
            schema = "station-console-access-response.v1",
            pid = Environment.ProcessId,
            instance_id = _instanceId,
            request_id = request.WireId,
            generated_at_utc = Stamp(),
            ok,
            error,
            result,
        });
    }

    // Linux UAPI statx uses a fixed 256-byte ABI on supported Linux targets.
    // Verify UID, file type, permissions and link count on the open descriptor.
    [StructLayout(LayoutKind.Explicit, Size = 256)]
    private struct Statx
    {
        [FieldOffset(0)] public uint Mask;
        [FieldOffset(16)] public uint Links;
        [FieldOffset(20)] public uint Uid;
        [FieldOffset(28)] public ushort Mode;
        [FieldOffset(40)] public ulong Size;
    }

    private const int ODirectory = 0x10000, ONoFollow = 0x20000, OCloExec = 0x80000,
        ONonBlock = 0x800, OWriteOnly = 1, OCreate = 0x40, OExcl = 0x80;
    private const int AtEmptyPath = 0x1000;
    private const uint BasicStats = 0x7ff;

    [DllImport("libc", SetLastError = true, EntryPoint = "open")]
    private static extern int Open(string path, int flags, uint mode);
    [DllImport("libc", SetLastError = true, EntryPoint = "openat")]
    private static extern int OpenAt(int dir, string path, int flags, uint mode);
    [DllImport("libc", SetLastError = true, EntryPoint = "statx")]
    private static extern int StatAt(int fd, string path, int flags, uint mask, out Statx result);
    [DllImport("libc", SetLastError = true, EntryPoint = "renameat")]
    private static extern int RenameAt(int oldDir, string oldPath, int newDir, string newPath);
    [DllImport("libc", SetLastError = true, EntryPoint = "unlinkat")]
    private static extern int UnlinkAt(int dir, string path, int flags);
    [DllImport("libc", EntryPoint = "geteuid")]
    private static extern uint EffectiveUid();

    private static int Fd(SafeFileHandle handle) => handle.DangerousGetHandle().ToInt32();

    private static SafeFileHandle Opened(int fd)
    {
        if (fd < 0)
            throw new IOException();
        return new SafeFileHandle((IntPtr) fd, ownsHandle: true);
    }

    private static Statx Check(SafeFileHandle fd, bool directory)
    {
        if (StatAt(Fd(fd), "", AtEmptyPath, BasicStats, out var stat) != 0 ||
            (stat.Mask & 0x20f) != 0x20f || stat.Uid != EffectiveUid() ||
            (stat.Mode & 0xf000) != (directory ? 0x4000 : 0x8000) ||
            (stat.Mode & 0xfff) != (directory ? 0x1c0 : 0x180) ||
            (!directory && stat.Links != 1))
            throw new IOException();
        return stat;
    }

    private static SafeFileHandle OpenPrivateDirectory(string path)
    {
        var dir = Opened(Open(path, ODirectory | ONoFollow | OCloExec, 0));
        try { Check(dir, true); return dir; }
        catch { dir.Dispose(); throw; }
    }

    private static byte[]? ClaimRequest(SafeFileHandle dir)
    {
        var fd = Fd(dir);
        var claim = $".station-console-access.{Guid.NewGuid():N}.claim";
        // Same private directory, atomic one-shot rename; never reopen or
        // replay a previously claimed request after process interruption.
        if (RenameAt(fd, RequestName, fd, claim) != 0)
            return null;
        try
        {
            using var file = Opened(OpenAt(fd, claim, ONoFollow | OCloExec | ONonBlock, 0));
            var stat = Check(file, false);
            if (stat.Size is 0 or > MaxRequestBytes)
                throw new IOException();
            using var stream = new FileStream(file, FileAccess.Read);
            var bytes = new byte[(int) stat.Size];
            stream.ReadExactly(bytes);
            if (stream.ReadByte() != -1)
                throw new IOException();
            return bytes;
        }
        finally { UnlinkAt(fd, claim, 0); }
    }

    private static void Publish(SafeFileHandle dir, string name, object value)
    {
        var bytes = JsonSerializer.SerializeToUtf8Bytes(value);
        if (bytes.Length > MaxResponseBytes)
            throw new IOException();
        var fd = Fd(dir);
        var temp = $".station-console-access.{Guid.NewGuid():N}.tmp";
        try
        {
            using (var file = Opened(OpenAt(fd, temp, OWriteOnly | OCreate | OExcl | ONoFollow | OCloExec, 0x180)))
            {
                Check(file, false);
                using var stream = new FileStream(file, FileAccess.Write);
                stream.Write(bytes);
                stream.Flush(flushToDisk: true);
            }
            if (RenameAt(fd, temp, fd, name) != 0)
                throw new IOException();
        }
        finally { UnlinkAt(fd, temp, 0); }
    }
}
