# Character profiles and the personality web

Use the scene-memory tool for what a character heard. Use the character-profile
checker before writing the next scene: it joins that character's own profile,
what they have noticed about the other person, and their directional impressions.
It reports supporting scene references and does not score people, predict an
encounter, or infer mutual attraction or consent. The runner is read-only.

From an extracted GM kit or repository root:

```sh
python3 skills/interpersonal-theory-of-mind-modeling/character_profile.py \
  --snapshot skills/interpersonal-theory-of-mind-modeling/character-profile-example.json \
  --observer clerk --subject guest --context romantic
```

Use the same JSON with the local MCP operation `review_character_profile`
(`snapshot`, `observer_id`, `subject_id`, `context`). The default context is
`general`. Romantic comparisons are enabled only when both characters are
explicitly marked adult and an encounter exists. Matches are cues for the
writer, not gates that permit a scene or override boundaries.

## Prepare a reviewed view of the scene

- `profiles[id]` carries the person's own traits, likes/dislikes, values, goals,
  pressures, boundaries and authored preferences. Rows include a source.
- `viewpoints[observer][subject]` describes one encounter direction. Record what
  the observer actually perceived, even if it is wrong. Put trust, affection,
  grievances, doubts and similar impressions in separate domain entries.
  No entry means no encounter recorded. Reverse directions are not interchangeable.
- A preference uses a normalized trait and value (e.g. `hair-color` and `blond`),
  its context, kind, and source. Missing observations are unknown; conflicting
  observations remain conflicting. A physical detail in a subject's canonical
  profile is never a substitute for something the observer noticed.
- For Beneath Dappled Oaks, use the existing Characters, Attraction/Intimacy,
  Personality Web and chapter evidence to prepare this snapshot. Use the
  reviewed state at the scene, not a later row. This version does not read or
  write the Drive workbook, populate every profile, or infer fields from prose.

The example deliberately gives the observer a different impression from the
subject's private profile. Swap the observer and subject to see that the
original impression is not reused in the reverse direction.

## Start from the existing Beneath Dappled Oaks exports

Run this from a checkout, or point the extracted GM kit at a directory with the
three continuity CSVs (`03-characters.csv`, `06-attraction-intimacy.csv`,
`13-directional-personality-web.csv`). The kit does not redistribute the CSVs.

```sh
python3 skills/interpersonal-theory-of-mind-modeling/bdo_profile_bridge.py \
  --exports data/state-of-mind/beneath-dappled-oaks \
  --observer BDO-C005 --subject BDO-C006
```

This lists existing row IDs, chapter labels and statuses for that direction. The
exports lag the published story; never assume the latest row is current at your
scene, and reconcile it against the chapter and original workbook first. To
prepare a snapshot, supply `--review reviewed.json` and redirect the output to a
**new** file, then run the checker on it. A minimal input is:

```json
{
  "schema": "fiction.bdo-reviewed-scene.v1",
  "scene_id": "reviewed.ch2.scene",
  "observer": "BDO-C005",
  "subject": "BDO-C006",
  "personality_id": "WEB-009",
  "rewrite_chapter": 2,
  "same_chapter_source": "Rewritten Ch. 2"
}
```

Use this chapter-2 row only after the viewpoint it records has formed. A
selected row from a later chapter or an unrecognized timeline label is refused.
For a same-chapter row, `same_chapter_source` confirms its exact source label
after checking that its events precede the scene. It does not guess order among
different scenes within the same chapter. For older chapters, omit that field.

The current export has 18 roster entries and no structured appearance columns.
All six attraction rows are person-specific imprints. Record general likes and
dislikes, appearance, and what was actually perceived as separately reviewed,
source-linked annotations. Leave undocumented traits unknown.

Optional reviewed inputs are
`observer_profile` (traits, values, goals, pressures, likes, dislikes,
boundaries and adult confirmation), `subject_adult`, `observations`, and
`preferences`. Use a source for each newly annotated preference, or
`record_id` for an eligible general preference in the observer's export. A
person-specific imprint is not a general type. The bridge copies only designated
viewpoint columns from the selected row and deliberately excludes author-only
contradictions and secrets. It does not open or modify the live Drive workbook.
