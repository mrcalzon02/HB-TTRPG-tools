using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
using Robust.Shared.GameObjects;
using Robust.Shared.IoC;
using Robust.Shared.Map;

namespace Content.Server._AsterReach.Telemetry;

public sealed partial class StationConsoleLiveTelemetrySystem
{
    [Dependency] private readonly SharedMapSystem _telemetryGridMaps = default!;
    [Dependency] private readonly SharedTransformSystem _telemetryGridTransforms = default!;
    [Dependency] private readonly ITileDefinitionManager _telemetryTileDefinitions = default!;

    private const int TelemetryMapLimit = 64;
    private const int TelemetryGridLimit = 128;
    private const int TelemetryTileLimit = 50_000;
    private const int TelemetryPerGridLimit = 30_000;
    private const int TelemetryScanLimit = 1_000_000;
    private const int TelemetryCoordinateLimit = 1_000_000;
    private const int TelemetryAxisLimit = 4096;
    private const int TelemetryLegendLimit = 4096;
    private readonly HashSet<int> _telemetryObservedTileTypes = new();
    // Distinguishes a capped global map catalogue from an exhaustive one.
    private bool _telemetryMapsTruncated;

    private static string TelemetryBoundedName(string name, string fallback)
    {
        var clean = new StringBuilder(Math.Min(name.Length, 128));
        foreach (var rune in name.EnumerateRunes())
        {
            // Rune enumeration replaces malformed UTF-16; omit replacements and
            // controls rather than placing them in the owner-local feed.
            if (Rune.IsControl(rune) || rune == Rune.ReplacementChar)
                continue;
            if (clean.Length + rune.Utf16SequenceLength > 128)
                break;
            clean.Append(rune.ToString());
        }
        return clean.Length == 0 ? fallback : clean.ToString();
    }

    private string TelemetryEntityName(EntityUid uid, string fallback) =>
        TryComp<MetaDataComponent>(uid, out var metadata)
            ? TelemetryBoundedName(metadata.EntityName, fallback)
            : fallback;

    // Capture solely on the simulation thread. All DTOs contain primitive values,
    // never live components. Coordinates are local tile indices, not world positions.
    private object CaptureMaps()
    {
        _telemetryObservedTileTypes.Clear();
        var mapIds = _telemetryGridMaps.GetAllMapIds();
        var orderedMaps = mapIds
            .Where(id => id != MapId.Nullspace && !id.IsClientSide)
            .OrderBy(id => (int) id)
            .Take(TelemetryMapLimit + 1)
            .ToArray();
        _telemetryMapsTruncated = orderedMaps.Length > TelemetryMapLimit;
        var maps = new List<object>();
        var remainingGrids = TelemetryGridLimit;
        var remainingTiles = TelemetryTileLimit;
        var remainingScan = TelemetryScanLimit;
        foreach (var mapId in orderedMaps.Take(TelemetryMapLimit))
        {
            var id = ((int) mapId).ToString(CultureInfo.InvariantCulture);
            var mapUid = _telemetryGridMaps.GetMap(mapId);
            var grids = new List<object>();
            var truncated = false;
            foreach (var grid in _telemetryGridMaps.GetAllGrids(mapId))
            {
                if (remainingGrids <= 0)
                {
                    truncated = true;
                    break;
                }
                remainingGrids--;
                var uid = grid.Owner;
                var gridId = uid.Id.ToString(CultureInfo.InvariantCulture);
                var (position, angle) = _telemetryGridTransforms.GetWorldPositionRotation(uid);
                if (!float.IsFinite(position.X) || !float.IsFinite(position.Y) ||
                    !double.IsFinite(angle.Theta) || Math.Abs(position.X) > TelemetryCoordinateLimit ||
                    Math.Abs(position.Y) > TelemetryCoordinateLimit ||
                    Math.Abs(angle.Theta) > TelemetryCoordinateLimit ||
                    grid.Comp.TileSize is < 1 or > 64)
                {
                    // Invalid native transforms cannot produce a truthful map position.
                    truncated = true;
                    continue;
                }

                var samples = new List<(int Y, int X, int Tile)>();
                var gridTruncated = false;
                long minX = 0, minY = 0, maxX = 0, maxY = 0;
                // Scanning empty tiles too makes the iteration bound apply to sparse
                // grids as well as dense ones. Empty space is never synthesized.
                foreach (var tile in _telemetryGridMaps.GetAllTiles(uid, grid.Comp, ignoreEmpty: false))
                {
                    if (remainingScan <= 0)
                    {
                        gridTruncated = true;
                        break;
                    }
                    remainingScan--;
                    if (tile.Tile.IsEmpty)
                        continue;
                    if (samples.Count >= TelemetryPerGridLimit || remainingTiles <= 0)
                    {
                        gridTruncated = true;
                        break;
                    }
                    // Preserve actual coordinates within the reader's bounded
                    // coordinate frame. Excluded cells are explicitly truncated,
                    // never projected into a smaller fictional footprint.
                    var x = (long) tile.X;
                    var y = (long) tile.Y;
                    var nextMinX = samples.Count == 0 ? x : Math.Min(minX, x);
                    var nextMinY = samples.Count == 0 ? y : Math.Min(minY, y);
                    var nextMaxX = samples.Count == 0 ? x + 1 : Math.Max(maxX, x + 1);
                    var nextMaxY = samples.Count == 0 ? y + 1 : Math.Max(maxY, y + 1);
                    if (nextMinX < -TelemetryCoordinateLimit ||
                        nextMinY < -TelemetryCoordinateLimit ||
                        nextMaxX > TelemetryCoordinateLimit ||
                        nextMaxY > TelemetryCoordinateLimit ||
                        nextMaxX - nextMinX > TelemetryAxisLimit ||
                        nextMaxY - nextMinY > TelemetryAxisLimit ||
                        (_telemetryObservedTileTypes.Count >= TelemetryLegendLimit &&
                         !_telemetryObservedTileTypes.Contains(tile.Tile.TypeId)))
                    {
                        gridTruncated = true;
                        continue;
                    }
                    minX = nextMinX;
                    minY = nextMinY;
                    maxX = nextMaxX;
                    maxY = nextMaxY;
                    remainingTiles--;
                    samples.Add((tile.Y, tile.X, tile.Tile.TypeId));
                    _telemetryObservedTileTypes.Add(tile.Tile.TypeId);
                }

                samples.Sort(static (a, b) =>
                {
                    var y = a.Y.CompareTo(b.Y);
                    return y == 0 ? a.X.CompareTo(b.X) : y;
                });
                var runs = new List<long[]>();
                long[] bounds = [0, 0, 0, 0];
                foreach (var (y, x, tileId) in samples)
                {
                    if (runs.Count == 0)
                        bounds = [x, y, (long) x + 1, (long) y + 1];
                    else
                    {
                        bounds[0] = Math.Min(bounds[0], x);
                        bounds[1] = Math.Min(bounds[1], y);
                        bounds[2] = Math.Max(bounds[2], (long) x + 1);
                        bounds[3] = Math.Max(bounds[3], (long) y + 1);
                    }
                    var last = runs.Count == 0 ? null : runs[^1];
                    if (last != null && last[0] == y && last[2] == x && last[3] == tileId)
                        last[2] = (long) x + 1;
                    else
                        runs.Add([y, x, (long) x + 1, tileId]);
                }

                truncated |= gridTruncated;
                grids.Add(new
                {
                    id = gridId,
                    name = TelemetryEntityName(uid, $"Grid {gridId}"),
                    bounds,
                    runs,
                    tiles = samples.Count,
                    truncated = gridTruncated,
                    origin = new[] { position.X, position.Y },
                    rotation = angle.Theta,
                    tile_size = (int) grid.Comp.TileSize,
                });
            }

            maps.Add(new
            {
                id,
                name = TelemetryEntityName(mapUid, $"Map {id}"),
                grids,
                truncated,
            });
        }
        return maps;
    }

    // The color is explicitly a deterministic console visualization palette,
    // not a sampled sprite color or a gameplay material property.
    private object CaptureTileLegend()
    {
        var legend = new Dictionary<string, object>();
        foreach (var id in _telemetryObservedTileTypes.OrderBy(id => id))
        {
            var key = id.ToString(CultureInfo.InvariantCulture);
            var name = _telemetryTileDefinitions.TryGetDefinition(id, out var tile)
                ? TelemetryBoundedName(tile.Name, $"Tile {key}")
                : $"Unknown tile {key}";
            var hue = unchecked((uint) id * 2654435761u);
            var r = 64 + (hue & 127);
            var g = 64 + ((hue >> 8) & 127);
            var b = 64 + ((hue >> 16) & 127);
            legend.Add(key, new { name, color = $"#{r:X2}{g:X2}{b:X2}" });
        }
        return legend;
    }
}
