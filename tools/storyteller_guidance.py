"""Offline, revision-aware lookup of canonical Storyteller's Handbook guidance."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


DATA_DIR = Path(__file__).resolve().parents[1] / "docs" / "storyteller-handbook" / "ai"
MAX_BYTES = 1250
TOPIC_ID = re.compile(r"[a-z][a-z0-9-]{0,39}")
REVISION = re.compile(r"[a-zA-Z0-9._-]{1,64}")


def _read(name: str) -> dict:
    path = DATA_DIR / (name + ".json")
    try:
        with path.open("rb") as source:
            raw = source.read(32769)
        if len(raw) > 32768:
            raise ValueError(f"Handbook resource exceeds its source bound: {name}")
        obj = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Handbook resource is unavailable or invalid: {name}") from exc
    if not isinstance(obj, dict):
        raise ValueError(f"Expected a handbook object: {name}")
    return obj


def _encode(packet: dict) -> bytes:
    return json.dumps(packet, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def get_guidance(topic_ids: list[str], *, known_revision: str | None = None,
                 max_bytes: int = MAX_BYTES) -> dict:
    """Return complete guidance modules that fit the compact JSON byte budget.

    Empty topic_ids requests discovery. Core is included automatically whenever
    known_revision differs from the installed handbook revision.
    """
    if type(max_bytes) is not int or not 1 <= max_bytes <= MAX_BYTES:
        raise ValueError(f"max_bytes must be an integer from 1 to {MAX_BYTES}")
    if known_revision is not None and (not isinstance(known_revision, str) or
                                       REVISION.fullmatch(known_revision) is None):
        raise ValueError("Invalid handbook revision")
    if (not isinstance(topic_ids, list) or len(topic_ids) > 4 or
            not all(isinstance(t, str) and TOPIC_ID.fullmatch(t) for t in topic_ids) or
            len(set(topic_ids)) != len(topic_ids)):
        raise ValueError("Supply up to four distinct handbook topic IDs")

    index = _read("index")
    revision = index.get("revision")
    records = index.get("modules")
    if (index.get("kind") != "advisory-static-guidance" or index.get("core") != "core" or
            not isinstance(revision, str) or not REVISION.fullmatch(revision) or
            not isinstance(records, list) or not 1 <= len(records) <= 32):
        raise ValueError("Invalid handbook guidance index")
    available = []
    for row in records:
        topic = row.get("id") if isinstance(row, dict) else None
        if (not isinstance(topic, str) or not TOPIC_ID.fullmatch(topic) or
                topic in available or topic == "index" or row.get("path") != topic + ".json"):
            raise ValueError("Invalid or duplicate handbook module reference")
        available.append(topic)
    if "core" not in available:
        raise ValueError("Handbook core is missing from the index")
    for topic in topic_ids:
        if topic not in available:
            raise ValueError(f"Unknown handbook topic {topic!r}; available: {', '.join(available)}")

    selected = list(dict.fromkeys((["core"] if known_revision != revision else []) + topic_ids))
    modules = []
    for topic in selected:
        module = _read(topic)
        rules = module.get("rules")
        if (module.get("id") != topic or module.get("revision") != revision or
                not isinstance(rules, list) or not 1 <= len(rules) <= 32 or
                not all(isinstance(r, str) and r.strip() for r in rules)):
            raise ValueError(f"Invalid or mismatched handbook module: {topic}")
        modules.append({"id": topic, "rules": rules})
    packet = {"kind": index["kind"], "revision": revision, "modules": modules}
    if not topic_ids:
        packet["available_topics"] = available
    required = len(_encode(packet))
    if required > max_bytes:
        raise ValueError(f"Complete guidance needs {required} UTF-8 bytes; budget is {max_bytes}. "
                         "Read core first, then request a topic with known_revision.")
    return packet


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topics", nargs="*", help="Up to four topic IDs; omit to discover topics")
    parser.add_argument("--known-revision", help="Revision of the core already in context")
    parser.add_argument("--max-bytes", type=int, default=MAX_BYTES, help="Compact JSON UTF-8 byte budget")
    args = parser.parse_args(argv)
    try:
        packet = get_guidance(args.topics, known_revision=args.known_revision, max_bytes=args.max_bytes)
    except ValueError as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    sys.stdout.buffer.write(_encode(packet))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
