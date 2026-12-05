"""Exercise the installed server from a separate, real MCP stdio client."""
import asyncio
import json
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills" / "interpersonal-theory-of-mind-modeling"))
import scene_memory


SCENE = {
    "schema": scene_memory.SCENE, "id": "harbor", "series": "sample", "segment": "one",
    "source_ref": "example/harbor", "canon_status": "draft",
    "characters": ["clerk", "scribe", "porter"], "presence_observations": [],
    "turns": [{"id": "first", "speaker": "scribe", "addressed_to": ["clerk"],
               "heard_by": ["scribe", "clerk"], "text": "Your blue ledger is here.", "claims": []}],
}


async def smoke() -> None:
    params = StdioServerParameters(command=sys.executable, args=["-I", "-B", str(HERE / "server.py")])
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as session:
        init = await session.initialize()
        names = sorted(tool.name for tool in (await session.list_tools()).tools)
        assert names == ["recall_scene", "review_actor_at_scene", "review_character_profile", "roll_dice", "storyteller_guidance"], names

        async def call(name, arguments):
            result = await session.call_tool(name, arguments)
            assert not result.isError and len(result.content) == 1, result
            return json.loads(result.content[0].text)

        dice = await call("roll_dice", {"command": "2d6+1"})
        assert len(dice["rolls"]) == 2 and all(1 <= n <= 6 for n in dice["rolls"])
        assert dice["total"] == sum(dice["rolls"]) + 1
        clerk = await call("recall_scene", {"scene": SCENE, "actor_id": "clerk", "cue": "ledger"})
        porter = await call("recall_scene", {"scene": SCENE, "actor_id": "porter", "cue": "ledger"})
        assert clerk["matches"][0]["memory_id"] == "harbor/first" and not porter["matches"]
        assert "speaker" not in clerk["matches"][0] and "segment" not in clerk["matches"][0]
        ledger = scene_memory.apply_scene(scene_memory.blank(), SCENE)
        after = await call("review_actor_at_scene", {"ledger": ledger, "actor_id": "clerk", "as_of": "harbor"})
        before = await call("review_actor_at_scene", {"ledger": ledger, "actor_id": "clerk", "before": "harbor"})
        assert "blue ledger" in json.dumps(after) and "blue ledger" not in json.dumps(before)
        example = (HERE.parents[1] / "skills" / "interpersonal-theory-of-mind-modeling"
                   / "character-profile-example.json")
        snapshot = json.loads(example.read_text(encoding="utf-8"))
        profile = await call("review_character_profile", {
            "snapshot": snapshot, "observer_id": "clerk", "subject_id": "guest", "context": "romantic"})
        assert profile["romance_assessed"] and profile["consent"] == "not-assessed"
        assert profile["preference_checks"][0]["status"] == "matches-observation"
        assert "auburn" not in json.dumps(profile) and "old map" not in json.dumps(profile)
        guidance = await call("storyteller_guidance", {"topic_ids": ["detail"]})
        assert guidance["kind"] == "advisory-static-guidance" and any(m["id"] == "detail" for m in guidance["modules"])
        encoded = json.dumps(guidance, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        assert len(encoded) <= 1250
        invalid = await session.call_tool("roll_dice", {"command": "11d6"})
        assert invalid.isError
        print(json.dumps({"server": init.serverInfo.name, "protocol": init.protocolVersion, "tools": names,
                          "rolls": dice["rolls"], "total": dice["total"], "clerk_matches": clerk["total"],
                          "porter_matches": porter["total"], "exclusive_boundary": "withheld",
                          "invalid_roll": "rejected", "guidance_bytes": len(encoded)}, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(smoke())
