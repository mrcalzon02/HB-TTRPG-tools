"""Bounded CSV export of station metrics history.

Uses the public station_metrics.history API only. No host sampling, game
queries, network, or native command execution. Long-form rows preserve the
actual reported UTC timestamp and finite value; unavailable values are blank.
Summaries cover exported observations, never claim statistics for omitted
downsampled points. The caller explicitly chooses any output destination.
"""
from __future__ import annotations

import csv
from datetime import datetime
import io
import math
import os
from pathlib import Path
import tempfile

import station_metrics

MAX_EXPORT_ROWS = 200_000
MAX_EXPORT_METRICS = 2048
MAX_EXPORT_BYTES = 64 * 1024**2
MAX_EXPORT_POINTS_PER_METRIC = 4000
_HISTORY_HEADER = ("metric","unit","timestamp_utc","value")
_SUMMARY_HEADER = (
    "metric","unit","exported_rows","observed_count","missing_count",
    "nonfinite_count","min","max","mean","coverage",
)


class MetricsExportError(ValueError):
    """Invalid history data or export exceeds a documented bound."""


class _BoundedText:
    def __init__(self):
        self.stream=io.StringIO(newline="")
        self.bytes=0
    def write(self,text):
        size=len(text.encode("utf-8"))
        if self.bytes+size>MAX_EXPORT_BYTES:
            raise MetricsExportError("CSV export exceeds byte limit; select a metric or shorter range.")
        self.bytes+=size
        return self.stream.write(text)
    def value(self):
        return self.stream.getvalue()


def _label(value,maximum,*,allow_empty=False):
    if (not isinstance(value,str) or len(value)>maximum or
            (not value and not allow_empty) or any(ord(c)<32 or 127<=ord(c)<160 or 0xD800<=ord(c)<=0xDFFF for c in value)):
        raise MetricsExportError("Invalid metrics CSV label.")
    # Labels come from the engine, but do not create spreadsheet formulas
    # if a caller supplies an arbitrary history snapshot. Numeric negative
    # values remain numbers; only text label positions are checked.
    if value.lstrip().startswith(("=","+","-","@")):
        raise MetricsExportError("Unsafe spreadsheet formula in metrics label.")
    return value


def _timestamp(value):
    if not isinstance(value,str) or len(value)>64 or not value.endswith(("Z","+00:00")):
        raise MetricsExportError("Expected an actual UTC sample timestamp.")
    try:
        parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset().total_seconds()!=0:
            raise ValueError("not UTC")
    except (TypeError,ValueError,OverflowError) as exc:
        raise MetricsExportError("Malformed UTC sample timestamp.") from exc
    # Preserve the original recorded precision/string, not the export time.
    return value


def _sample_value(value):
    if value is None:
        return None,"missing"
    if type(value) not in (int,float):
        raise MetricsExportError("Invalid nonnumeric metrics reading.")
    try:
        finite=math.isfinite(value)
    except OverflowError:
        finite=False
    if not finite:
        # A malformed non-finite number contributes neither value nor
        # observed count. Distinguish it from explicitly missing samples.
        return None,"nonfinite"
    return value,"observed"


def _mean(values):
    if not values:
        return None
    # Divide before summing so even very large finite supplied observations
    # cannot overflow an otherwise valid finite arithmetic mean.
    try:
        result=math.fsum(value/len(values) for value in values)
    except OverflowError as exc:
        raise MetricsExportError("Computed aggregate exceeded finite bounds.") from exc
    if not math.isfinite(result):
        raise MetricsExportError("Computed aggregate is not finite.")
    return result


def build_csv(snapshot):
    """Build history/summary CSV from an actual public history snapshot.

    Returns strings plus per-metric aggregate metadata. Input is never
    modified. The two CSV outputs are bounded separately.
    """
    if not isinstance(snapshot,dict) or not isinstance(snapshot.get("series"),dict):
        raise MetricsExportError("Expected station metrics history.")
    series=snapshot["series"]
    units=snapshot.get("units",{})
    if not isinstance(units,dict) or len(series)>MAX_EXPORT_METRICS:
        raise MetricsExportError("Metrics export catalogue exceeds limits.")
    retained=snapshot.get("sample_count")
    if retained is not None and (type(retained) is not int or retained<0 or retained>station_metrics.MAX_SAMPLES):
        raise MetricsExportError("Invalid retained history sample count.")
    if "downsampled" in snapshot and type(snapshot["downsampled"]) is not bool:
        raise MetricsExportError("Invalid history coverage metadata.")
    downsampled=snapshot.get("downsampled")
    window=snapshot.get("range_seconds")
    if window is not None and (type(window) not in (int,float) or not 0<window<=station_metrics.RETENTION_SECONDS or not math.isfinite(window)):
        raise MetricsExportError("Invalid metrics history range.")
    history_out=_BoundedText()
    summary_out=_BoundedText()
    history_writer=csv.writer(history_out,lineterminator="\n")
    summary_writer=csv.writer(summary_out,lineterminator="\n")
    history_writer.writerow(_HISTORY_HEADER)
    summary_writer.writerow(_SUMMARY_HEADER)
    total=0
    aggregates={}
    for key in sorted(series,key=lambda k:str(k)):
        metric=_label(key,2048)
        unit=_label(units.get(key,""),64,allow_empty=True)
        rows=series[key]
        if not isinstance(rows,list) or len(rows)>MAX_EXPORT_POINTS_PER_METRIC or (retained is not None and len(rows)>retained):
            raise MetricsExportError("Metric series exceeds export point limit.")
        total+=len(rows)
        if total>MAX_EXPORT_ROWS:
            raise MetricsExportError("CSV export exceeds row limit; select a metric or shorter range.")
        observed=[]
        missing=nonfinite=0
        first=last=None
        for point in rows:
            if not isinstance(point,dict) or set(point)!={"timestamp_utc","value"}:
                raise MetricsExportError("Malformed metrics history point.")
            timestamp=_timestamp(point["timestamp_utc"])
            actual,status=_sample_value(point["value"])
            if status=="observed":
                observed.append(actual)
            elif status=="missing":
                missing+=1
            else:
                nonfinite+=1
            if first is None:
                first=timestamp
            last=timestamp
            history_writer.writerow((metric,unit,timestamp,"" if actual is None else actual))
        minimum=min(observed) if observed else None
        maximum=max(observed) if observed else None
        mean=_mean(observed)
        full=(downsampled is False and type(retained) is int and len(rows)==retained)
        coverage="full_retained_range" if full else "exported_observations_only"
        aggregate={
            "metric":metric,"unit":unit,"exported_rows":len(rows),
            "observed_count":len(observed),"missing_count":missing,
            "nonfinite_count":nonfinite,"min":minimum,"max":maximum,
            "mean":mean,"coverage":coverage,
            "first_timestamp_utc":first,"last_timestamp_utc":last,
        }
        summary_writer.writerow(tuple("" if aggregate[k] is None else aggregate[k] for k in _SUMMARY_HEADER))
        aggregates[metric]=aggregate
    return {
        "schema":"station-metrics-csv-export.v1",
        "range_seconds":window,
        "retained_sample_count":retained,"downsampled":downsampled,
        "exported_rows":total,"metric_count":len(aggregates),
        "history_csv":history_out.value(),"summary_csv":summary_out.value(),
        "aggregates":aggregates,
        "aggregate_scope":"actual exported finite observations; omitted samples are not reconstructed",
    }


def snapshot_csv(key=None,range_seconds=3600,max_points=MAX_EXPORT_POINTS_PER_METRIC):
    """Fetch the bounded public history snapshot and prepare both CSV views."""
    if type(max_points) is not int or not 1<=max_points<=MAX_EXPORT_POINTS_PER_METRIC:
        raise MetricsExportError("Invalid metrics CSV point limit.")
    return build_csv(station_metrics.history(key,range_seconds,max_points))


def _write_csv_noreplace(destination,text):
    from station_diagnostics import _open_owned_directory
    import secrets
    path=Path(destination).expanduser().absolute()
    if path.suffix.lower()!=".csv":raise MetricsExportError("Choose a .csv export filename.")
    raw=text.encode("utf-8")
    if len(raw)>MAX_EXPORT_BYTES:raise MetricsExportError("CSV export exceeds file size limit.")
    fd=_open_owned_directory(path.parent);temporary=None
    try:
        name=".station-metrics-"+secrets.token_hex(16)+".tmp"
        out=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=fd);temporary=name
        with os.fdopen(out,"wb") as stream:
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        os.link(temporary,path.name,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
        os.unlink(temporary,dir_fd=fd);temporary=None;os.fsync(fd)
    finally:
        if temporary is not None:
            try:os.unlink(temporary,dir_fd=fd)
            except FileNotFoundError:pass
        os.close(fd)
    return str(path)

def export_snapshot(destination,snapshot,*,view="history"):
    if view not in ("history","summary"):raise MetricsExportError("Choose history or summary CSV.")
    prepared=build_csv(snapshot)
    target=_write_csv_noreplace(destination,prepared[view+"_csv"])
    return {k:v for k,v in prepared.items() if k not in ("history_csv","summary_csv")} | {"file":target,"path":target,"status":"exported","view":view}

def export_csv(destination,key=None,range_seconds=3600,max_points=MAX_EXPORT_POINTS_PER_METRIC,*,view="history"):
    """Explicitly write one completed CSV (history or summary), no overwrite.

    The aggregate metadata is returned for UI display even when the selected
    file is the history CSV. To save the companion view, choose another file
    and call with view='summary'; no implicit second output or side effect.
    """
    if view not in ("history","summary"):
        raise MetricsExportError("Choose history or summary CSV.")
    prepared=snapshot_csv(key,range_seconds,max_points)
    path=_write_csv_noreplace(destination,prepared[view+"_csv"])
    return {k:v for k,v in prepared.items() if k not in ("history_csv","summary_csv")} | {
        "file":path,"view":view,
    }
