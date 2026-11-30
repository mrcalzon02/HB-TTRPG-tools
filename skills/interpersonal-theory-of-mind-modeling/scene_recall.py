"""Read one fictional actor's perspective at a reviewed scene boundary."""
import argparse
import json
from pathlib import Path

import scene_memory as memory


def _timeline(scenes, supplied):
    if not isinstance(scenes, dict) or not 1 <= len(scenes) <= 10000:
        raise memory.SceneError("Expected a bounded, nonempty scene ledger")
    for sid, scene in scenes.items():
        memory._id(sid)
        if not isinstance(scene, dict):
            raise memory.SceneError("Invalid scene record")
    if supplied is not None:
        if (not isinstance(supplied, list) or len(supplied) != len(scenes) or
                any(not isinstance(sid, str) for sid in supplied) or set(supplied) != set(scenes)):
            raise memory.SceneError("Scene order must name each recorded scene exactly once")
        return supplied, "caller-supplied-application-order"
    if len(scenes) == 1:
        return list(scenes), "single-recorded-scene"
    raise memory.SceneError("A multi-scene v1 ledger needs a reviewed scene_order for a historical cutoff")


def actor_recall(ledger, actor_id, *, as_of=None, before=None, limit=8, scene_order=None):
    """Return bounded observed presence, heard speech and attributed beliefs; input stays immutable."""
    memory._id(actor_id)
    if not isinstance(ledger, dict) or ledger.get("schema") != memory.LEDGER:
        raise memory.SceneError("Expected a fiction scene-memory ledger")
    if (as_of is None) == (before is None) or type(limit) is not int or not 1 <= limit <= 8:
        raise memory.SceneError("Choose one cutoff and a limit of 1 through 8 per section")
    cutoff = memory._id(before if before is not None else as_of)
    scenes = ledger.get("scenes")
    order, basis = _timeline(scenes, scene_order)
    if cutoff not in order:
        raise memory.SceneError("Unknown cutoff scene")
    visible = order[:order.index(cutoff) + (before is None)]
    characters = ledger.get("characters")
    if not isinstance(characters, dict):
        raise memory.SceneError("Invalid character ledger")
    roster = set(characters)
    state = characters.get(actor_id, {})
    if not isinstance(state, dict) or any(not isinstance(state.get(k, []), list)
            for k in ("presence", "memories", "beliefs")):
        raise memory.SceneError("Malformed actor perspective")
    try:
        presence = {p["scene_id"]: p["recognized"] for p in state.get("presence", [])}
        utterances = {m["memory_id"]: m for m in state.get("memories", [])}
        beliefs_by_scene = {}
        for belief in state.get("beliefs", []):
            sid = belief["update_id"].split("/", 1)[0]
            beliefs_by_scene.setdefault(sid, []).append(belief)
        observations, statements, beliefs = [], [], []
        heard = {}
        for sid in visible:
            recognized = presence.get(sid, [])
            if not isinstance(recognized, list):
                raise memory.SceneError("Invalid recognized attendees")
            for person in recognized:
                observations.append({"scene_id": sid, "recognized": memory._id(person)})
            for turn in scenes[sid]["turns"]:
                listeners = memory._actors(turn["heard_by"], roster)
                speaker = memory._id(turn["speaker"])
                if speaker not in listeners:
                    raise memory.SceneError("Invalid source speaker or listener list")
                if actor_id not in listeners:
                    continue
                attribution = speaker if speaker == actor_id or speaker in recognized else None
                turn_ref = sid + "/" + turn["id"]
                mem = utterances.get(turn_ref)
                if mem is None or mem["scene_id"] != sid or mem["speaker"] != speaker:
                    raise memory.SceneError("Heard turn lacks the actor's matching source memory")
                utterance = mem["utterance"]
                if not isinstance(utterance, str):
                    raise memory.SceneError("Invalid recorded utterance")
                statements.append({"scene_id": sid, "speaker": attribution,
                                   "utterance": utterance[:220], "truncated": len(utterance) > 220})
                for claim in turn["claims"]:
                    if claim["stance"] not in memory.STANCES or not isinstance(claim["proposition"], str):
                        raise memory.SceneError("Invalid attributed claim")
                    heard[turn_ref + "/" + claim["id"]] = claim
            for belief in beliefs_by_scene.get(sid, []):
                support = heard.get(belief["claim_ref"])
                if support is None or belief["holder"] != actor_id:
                    continue
                if belief["belief"] not in memory.BELIEFS or belief["confidence"] not in memory.CONFIDENCE:
                    raise memory.SceneError("Invalid recorded belief")
                prop = support["proposition"]
                beliefs.append({"scene_id": sid, "proposition": prop[:180], "truncated": len(prop) > 180,
                                "speech_stance": support["stance"], "assessment": belief["belief"],
                                "confidence": belief["confidence"]})
    except (KeyError, TypeError, AttributeError) as exc:
        raise memory.SceneError("Malformed actor or scene evidence") from exc
    sections = {"observations": observations, "statements": statements, "beliefs": beliefs}
    return {"schema": "fiction.actor-recall.v1", "actor_id": actor_id,
            "boundary": {"scene_id": cutoff, "mode": "before" if before is not None else "as_of"},
            "chronology_basis": basis, "objective_truth": "not-established",
            "counts": {name: len(rows) for name, rows in sections.items()},
            **{name: rows[-limit:] for name, rows in sections.items()}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger", type=Path, required=True)
    p.add_argument("--actor", required=True)
    cut = p.add_mutually_exclusive_group(required=True)
    cut.add_argument("--as-of")
    cut.add_argument("--before")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--scene-order", nargs="+", help="Reviewed application order, required for multi-scene v1 ledgers")
    opts = p.parse_args(argv)
    try:
        result = actor_recall(memory.read_json(opts.ledger), opts.actor, as_of=opts.as_of,
                              before=opts.before, limit=opts.limit, scene_order=opts.scene_order)
    except (ValueError, OSError) as exc:
        p.exit(2, f"blocked: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
