"""Join reviewed Beneath Dappled Oaks continuity CSV rows to a Foundry scene."""
import argparse
import csv
import json
from pathlib import Path

from character_profile import obj, require, rows, token, words, review_character

ROSTER = "03-characters.csv"
ATTRACTION = "06-attraction-intimacy.csv"
WEB = "13-directional-personality-web.csv"
IMPRESSION_COLUMNS = {
    "personality": "Observer's Personality Model",
    "trust": "Trust Domains",
    "attachment": "Affection / Attachment",
    "threat": "Fear / Threat Model",
    "resentment": "Resentment / Jealousy / Envy",
    "respect": "Admiration / Respect",
    "expected-behavior": "Expected Behavior",
}
LIMIT = 512 * 1024


def read_rows(root, filename, key, fields):
    path = root / filename
    require(path.stat().st_size <= LIMIT, f"{filename} exceeds the input limit")
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        names = reader.fieldnames or []
        require(len(set(names)) == len(names) and {key, *fields}.issubset(names),
                f"Missing or ambiguous CSV headings: {filename}")
        result = {}
        for row in reader:
            require(None not in row and all(value is not None for value in row.values()),
                    f"Malformed record in {filename}")
            ref = token(row[key].strip())
            require(ref not in result, f"Duplicate record ID in {filename}: {ref}")
            result[ref] = row
        return result


def source_rows(root, observer, subject):
    observer, subject = token(observer), token(subject)
    require(observer != subject, "Observer and subject must differ")
    roster = read_rows(root, ROSTER, "Character ID", {"Name"})
    require(observer in roster and subject in roster, "Actor missing from the exported roster")
    web = read_rows(root, WEB, "Web ID", {
        "Observer Character ID", "Subject Character ID", "Chapter / Time", "Status",
        *IMPRESSION_COLUMNS.values(),
    })
    attraction = read_rows(root, ATTRACTION, "Attraction ID", {"Character ID", "Entry Type", "Linked Person"})
    return (
        {ref: row for ref, row in web.items()
         if (row["Observer Character ID"], row["Subject Character ID"]) == (observer, subject)},
        {ref: row for ref, row in attraction.items() if row["Character ID"] == observer},
    )


def candidates(web, attraction):
    return {
        "personality_rows": [{"id": ref, "time": row["Chapter / Time"], "status": row["Status"]}
                             for ref, row in web.items()],
        "preference_rows": [{"id": ref, "kind": row["Entry Type"]} for ref, row in attraction.items()],
        "state": "source-candidates-not-a-current-scene",
    }


def build(web, attraction, scene, observer, subject):
    scene = obj(scene)
    require(scene.get("schema") == "fiction.bdo-reviewed-scene.v1", "Unsupported review format")
    require(scene.get("observer") == observer and scene.get("subject") == subject,
            "Reviewed scene and requested perspective do not match")
    as_of = token(scene.get("scene_id"))
    profile = obj(scene.get("observer_profile", {}))
    require(set(profile).issubset({"adult", "traits", "values", "goals", "pressures",
                                  "likes", "dislikes", "boundaries"}), "Unexpected profile field")
    profiles = {observer: dict(profile), subject: {"adult": scene.get("subject_adult") is True}}
    prefs = []
    for entry in rows(scene.get("preferences", [])):
        entry = obj(entry)
        ref = entry.get("record_id")
        if ref is not None:
            ref = token(ref)
            require(ref in attraction, f"Attraction row not owned by observer: {ref}")
            row = attraction[ref]
            require("preference" in row["Entry Type"].casefold() and not row["Linked Person"].strip(),
                    f"Do not turn a person-specific imprint into a general preference: {ref}")
            source = f"{ATTRACTION}#{ref}"
        else:
            source = words(entry.get("source"))
        # A prose row is evidence, not an automatic conversion into a typed preference.
        domain, kind = words(entry.get("domain")), words(entry.get("kind"))
        require(domain in ("general", "romantic") and kind in ("like", "dislike", "attraction", "boundary"),
                "Unknown preference context or kind")
        require(kind != "attraction" or domain == "romantic", "Attraction must use romantic context")
        prefs.append({"trait": token(entry.get("trait")), "value": token(entry.get("value")),
                      "kind": kind, "domain": domain, "source": source})
    profiles[observer]["preferences"] = prefs
    viewpoints = {observer: {}}
    ref = scene.get("personality_id")
    observations = rows(scene.get("observations", []))
    if ref is not None:
        ref = token(ref)
        require(ref in web, f"Personality row is not for this viewpoint: {ref}")
        row = web[ref]
        impressions = [{"domain": domain, "text": words(row[column]),
                        "source": f"{WEB}#{ref}"}
                       for domain, column in IMPRESSION_COLUMNS.items()
                       if row[column].strip()]
        viewpoints[observer][subject] = {"observations": observations, "impressions": impressions}
    elif observations:
        viewpoints[observer][subject] = {"observations": observations, "impressions": []}
    snapshot = {
        "schema": "fiction.character-profile-snapshot.v1", "scene_id": as_of,
        "profiles": profiles, "viewpoints": viewpoints,
    }
    # Validate both contexts even when downstream preparation will use only one.
    for context in ("general", "romantic"):
        review_character(snapshot, observer, subject, context)
    return snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exports", required=True, type=Path)
    parser.add_argument("--observer", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--review", type=Path, help="Explicitly reviewed scene mapping; omit to list source IDs")
    args = parser.parse_args()
    try:
        web, attraction = source_rows(args.exports, args.observer, args.subject)
        if args.review is None:
            result = candidates(web, attraction)
        else:
            with args.review.open("rb") as file:
                data = file.read(LIMIT + 1)
            require(len(data) <= LIMIT, "Reviewed scene exceeds the input limit")
            result = build(web, attraction, json.loads(data), args.observer, args.subject)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f"blocked: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
