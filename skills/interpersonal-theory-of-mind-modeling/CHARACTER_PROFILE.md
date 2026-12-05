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
