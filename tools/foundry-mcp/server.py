"""Local MCP stdio adapter for canonical Foundry operations."""
import json
from pathlib import Path
import sys
from typing import Annotated, Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

# Load the fixed helpers included with this checkout or extracted portable kit.
SKILLS = Path(__file__).resolve().parents[2] / "skills"
sys.path[:0] = [str(SKILLS.parent / "tools"), str(SKILLS / "tabletop-dice-rolling" / "scripts"),
                str(SKILLS / "interpersonal-theory-of-mind-modeling")]
import secure_dice
import scene_memory
import scene_recall
from character_profile import review_character
from storyteller_guidance import get_guidance


server = FastMCP("Calzon's TTRPG Foundry", log_level="WARNING")
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
ActorId = Annotated[str, Field(pattern=r"^[A-Za-z][A-Za-z0-9_.:-]{0,79}$")]
Record = dict[str, Any]


def compact(record: Record) -> str:
    return json.dumps(record, ensure_ascii=False, separators=(",", ":"))


def bounded(record: Record, limit: int) -> None:
    if len(compact(record).encode("utf-8")) > limit:
        raise ValueError("Inline record exceeds the tool input budget")


@server.tool(annotations=READ, structured_output=False)
def roll_dice(command: Annotated[str, Field(min_length=1, max_length=100)]) -> str:
    """Roll tabletop dice with the canonical OS-random helper, for example 2d6+1."""
    return compact(secure_dice.roll_command(command))


@server.tool(annotations=READ, structured_output=False)
def recall_scene(scene: Record, actor_id: ActorId,
                 cue: Annotated[str, Field(min_length=1, max_length=120)],
                 limit: Annotated[int, Field(ge=1, le=5)] = 3) -> str:
    """Recall cue-matched dialogue for one actor from an inline fiction.scene-memory-scene.v1."""
    bounded(scene, 64 * 1024)
    ledger = scene_memory.apply_scene(scene_memory.blank(), scene)
    result = scene_memory.recall(ledger, actor_id, cue, limit=limit)
    for match in result["matches"]:
        # The canonical search reports the source speaker even when the listener
        # did not recognize them. Actor attribution belongs to the boundary tool.
        match.pop("speaker", None)
        match.pop("segment", None)
        text = match["utterance"]
        match["utterance"] = text[:360]
        match["utterance_truncated"] = len(text) > 360
    return compact(result)


@server.tool(annotations=READ, structured_output=False)
def review_actor_at_scene(ledger: Record, actor_id: ActorId, as_of: ActorId | None = None,
                          before: ActorId | None = None,
                          limit: Annotated[int, Field(ge=1, le=8)] = 3,
                          scene_order: Annotated[list[ActorId], Field(max_length=512)] | None = None) -> str:
    """Read one actor at an inclusive as_of or exclusive before scene in an inline ledger."""
    bounded(ledger, 512 * 1024)
    result = scene_recall.actor_recall(ledger, actor_id, as_of=as_of, before=before,
                                       limit=limit, scene_order=scene_order)
    return compact(result)


@server.tool(annotations=READ, structured_output=False)
def review_character_profile(snapshot: Record, observer_id: ActorId, subject_id: ActorId,
                             context: str = "general") -> str:
    """Compare a fictional character's preferences and observed traits at one reviewed scene."""
    bounded(snapshot, 512 * 1024)
    return compact(review_character(snapshot, observer_id, subject_id, context))


@server.tool(annotations=READ, structured_output=False)
def storyteller_guidance(topic_ids: Annotated[list[str], Field(max_length=4)],
                         known_revision: str | None = None,
                         max_bytes: Annotated[int, Field(ge=1, le=1250)] = 1250) -> str:
    """Get compact Foundry handbook guidance for up to four topic IDs; [] discovers available topics."""
    return compact(get_guidance(topic_ids, known_revision=known_revision, max_bytes=max_bytes))


if __name__ == "__main__":
    server.run(transport="stdio")
