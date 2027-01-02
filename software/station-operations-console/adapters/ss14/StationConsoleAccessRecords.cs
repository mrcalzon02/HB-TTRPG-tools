using System;

namespace Content.Server.Database;

// Deliberately excludes addresses, hardware IDs and unrelated account metadata.
public sealed record StationConsoleAccessListRow(Guid Id, string? Name);
public sealed record StationConsoleBanRow(int Id, string Reason, DateTime? Expires, bool Pardoned,
    StationConsoleAccessListRow[] Users, bool UsersTruncated);
