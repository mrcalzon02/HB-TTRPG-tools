#!/usr/bin/env python3
"""Read a character's side of a scene or roll dice at the table."""
import argparse
import json
from pathlib import Path
import sys


SKILLS = Path(__file__).resolve().parents[1] / "skills"
MIND = SKILLS / "interpersonal-theory-of-mind-modeling"
DICE = SKILLS / "tabletop-dice-rolling" / "scripts"
sys.path[:0] = [str(MIND), str(DICE)]
import scene_memory
import scene_recall
import secure_dice


def show_actor(packet):
    """Render the public actor projection without inspecting the GM's ledger."""
    print(f'{packet["actor_id"]} | {packet["boundary"]["mode"].replace("_", " ")} {packet["boundary"]["scene_id"]}')
    sections = (
        ("observations", "People recognized", lambda row: row["recognized"]),
        ("statements", "Words heard", lambda row: f'{row["speaker"] or "Unrecognized voice"} — “{row["utterance"]}”'),
        ("beliefs", "Recorded beliefs", lambda row: f'{row["assessment"]} ({row["confidence"]} confidence) — {row["proposition"]}'),
    )
    for key, heading, describe in sections:
        rows = packet[key]
        total = packet["counts"][key]
        suffix = f" (latest {len(rows)} of {total})" if total > len(rows) else ""
        print(f"\n{heading}{suffix}")
        if not rows:
            print("  None recorded.")
        for row in rows:
            print("  " + describe(row) + (" […]" if row.get("truncated") else ""))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Campaign history across several scenes: see "
               "skills/interpersonal-theory-of-mind-modeling/SCENE_MEMORY.md.")
    commands = parser.add_subparsers(dest="command")
    demo = commands.add_parser("demo", help="read the harbor clerk's account of a sample scene")
    view = commands.add_parser("view", help="read one actor's perspective from your reviewed scene JSON")
    view.add_argument("scene", type=Path, help="an annotated fiction.scene-memory-scene.v1 file")
    view.add_argument("--actor", required=True, help="case-sensitive character ID from the scene roster")
    for command in (view, demo):
        command.add_argument("--json", action="store_true", help="emit the compact actor projection as JSON")
    dice = commands.add_parser("roll", help="roll dice using the Homebrew tabletop roller")
    dice.add_argument("expression", nargs="+", help="e.g. 2d6+1 or 4d6 individual")
    options = parser.parse_args(argv)
    try:
        if options.command == "roll":
            result = secure_dice.roll_command(" ".join(options.expression))
            print(result["spoken"])
            return 0
        sample = options.command in (None, "demo")
        path = MIND / "harbor-clerk-scene.json" if sample else options.scene
        actor = "clerk" if sample else options.actor
        scene = scene_memory.read_json(path)
        ledger = scene_memory.apply_scene(scene_memory.blank(), scene)
        if actor not in ledger["characters"]:
            parser.error("Actor ID is absent from this scene. Check the reviewed scene's character roster.")
        packet = scene_recall.actor_recall(ledger, actor, as_of=scene["id"])
        if getattr(options, "json", False):
            print(json.dumps(packet, ensure_ascii=False, separators=(",", ":")))
        else:
            show_actor(packet)
            if sample:
                print("\nAt the table, answer in the clerk's voice using the words heard above. "
                      "Treat recorded beliefs as the clerk's interpretation.")
                print("For your own scene, run: python tools/gm-quickstart.py view YOUR_SCENE.json --actor CHARACTER_ID")
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Could not read this request: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
