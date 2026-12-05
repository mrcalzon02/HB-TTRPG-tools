"""Read-only, source-backed viewpoint packet for fictional scene preparation."""
import argparse
import json
from pathlib import Path
import re

TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_.:-]{0,79}")
DOMAINS = {"general", "romantic"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def token(value):
    require(isinstance(value, str) and bool(TOKEN.fullmatch(value)), "Invalid identifier")
    return value


def words(value):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 300, "Invalid text")
    return value


def obj(value):
    require(isinstance(value, dict), "Expected an object")
    return value


def rows(value):
    require(isinstance(value, list) and len(value) <= 32, "Expected up to 32 rows")
    return value


def note(row):
    row = obj(row)
    return {"text": words(row.get("text")), "source": words(row.get("source"))}


def trait(row):
    row = obj(row)
    return {"trait": token(row.get("trait")), "value": token(row.get("value")),
            "source": words(row.get("source"))}


def review_character(snapshot, observer_id, subject_id, context="general"):
    """Read one direction only; source is a writer-reviewed snapshot for one scene."""
    observer_id, subject_id = token(observer_id), token(subject_id)
    require(context in DOMAINS and observer_id != subject_id, "Invalid context or identical actors")
    require(obj(snapshot).get("schema") == "fiction.character-profile-snapshot.v1",
            "Unsupported character snapshot")
    scene = token(snapshot.get("scene_id"))
    profiles = obj(snapshot.get("profiles"))
    observer = obj(profiles.get(observer_id))
    relationships = obj(obj(snapshot.get("viewpoints")).get(observer_id, {}))
    edge = relationships.get(subject_id)
    subject = obj(profiles.get(subject_id, {}))
    eligible = (context == "romantic" and observer.get("adult") is True
                and subject.get("adult") is True)
    summary = {
        "schema": "fiction.character-perspective.v1", "scene_id": scene,
        "observer": observer_id, "subject": subject_id, "context": context,
        "observer_profile": {
            "traits": [trait(x) for x in rows(observer.get("traits", []))],
            **{key: [note(x) for x in rows(observer.get(key, []))]
               for key in ("values", "goals", "pressures", "likes", "dislikes", "boundaries")},
        },
        "encounter_recorded": edge is not None, "observations": [], "impressions": [],
        "preference_checks": [], "romance_assessed": eligible and edge is not None,
        "reciprocity": "not-assessed", "consent": "not-assessed", "scene_outcome": "not-inferred",
    }
    if edge is None:
        return summary
    edge = obj(edge)
    observations = [trait(x) for x in rows(edge.get("observations", []))]
    summary["observations"] = observations
    summary["impressions"] = [
        {"domain": token(obj(x).get("domain")), **note(x)}
        for x in rows(edge.get("impressions", []))
    ]
    by_trait = {}
    for row in observations:
        by_trait.setdefault(row["trait"], []).append(row)
    for preference in rows(observer.get("preferences", [])):
        preference = obj(preference)
        domain = preference.get("domain")
        require(isinstance(domain, str) and domain in DOMAINS, "Invalid preference domain")
        if domain != context or (domain == "romantic" and not eligible):
            continue
        wanted = trait(preference)
        kind = preference.get("kind")
        require(kind in ("like", "dislike", "attraction", "boundary"), "Invalid preference kind")
        require(kind != "attraction" or domain == "romantic", "Attraction must be adult romantic context")
        evidence = by_trait.get(wanted["trait"], [])
        values = {x["value"] for x in evidence}
        status = ("unknown" if not values else "conflicting-observations" if len(values) > 1
                  else "matches-observation" if wanted["value"] in values else "does-not-match")
        summary["preference_checks"].append({
            **wanted, "kind": kind, "status": status,
            "observation_sources": list(dict.fromkeys(x["source"] for x in evidence)),
        })
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, type=Path)
    parser.add_argument("--observer", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--context", choices=sorted(DOMAINS), default="general")
    args = parser.parse_args()
    try:
        with args.snapshot.open("rb") as stream:
            data = stream.read(512 * 1024 + 1)
        require(len(data) <= 512 * 1024, "Snapshot exceeds the input budget")
        result = review_character(json.loads(data), args.observer, args.subject, args.context)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"blocked: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
