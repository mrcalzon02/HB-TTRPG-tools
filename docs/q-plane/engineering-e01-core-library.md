# E01 — reusable Q-Plane core v0.1

Reconciled base commit: 940acb317800096883338d615fad58611b2b24fd. [Research register](comparative-mathematics-research-register.md) · [I01 typed composition](integrated-i01-typed-relational-composition.md) · [Foundations](../q-plane-math-theory.md).

Status: dependency-free ES module for abstract finite admissibility relations. Not a complete Q geometry or probability engine, new physical theory, or evidence of exclusive Q mathematics. No particle/material model or radiological calculation. Original signed branches and nonzero parasitic Delta requirement remain separate from internal relation algebra.

## Public API

Import from `tools/q-plane/core.mjs`. Run the standalone test entry with `node tests/q-plane-core.test.mjs`. Functions accept JSON-compatible plain data (not hostile JS objects, proxies, accessors, cyclic data). Synchronous immutable result objects: ok (value or structural gate), invalid (malformed input), undefined (incompatible operation), unsupported (no adopted rule), determined/ambiguous/contradictory (query within declared support). Contradictory means no admissible target for this specific source/context query, not that every source is impossible. Empty relation is a valid representation. No invented probabilities.

Boundary fields exactly: attachment, branch (VT+, VT-, VR+, VR-), progression, frame, epoch (safe integer), quantity, unit, context (namespace ID), domain (ordered unique nonempty string labels). IDs are nonempty trimmed strings of at most 256 UTF-16 code units. Epoch meaning and ID namespaces caller-declared; no automatic conversion. Domain order and IDs are structural identity.

- boundary(b): validates and copies boundary.
- createRelation({id,from,to,contexts,tuples}): creates relation with source lineage. contexts is ordered nonempty unique labels; tuples [context,source,target], canonicalized and deduplicated. Endpoints share context namespace.
- restoreRelation(record): validates serialized schema and copies it. Claimed lineage not authenticated.
- compose(left,right,id): exact scoped join, matching intermediate type and identical ordered context domain. Lineage ordered concatenation. No single geometric arc closure implied.
- identity(type,contexts,id): internal neutral relation, empty lineage. Not permission for geometric self-reference.
- converse(relation,id): swaps endpoints, reverses lineage and signs. Not necessarily inverse.
- query(relation,source,context=null): targets and matching endpoint tuples, conditional or existential over context. Not a full intermediate-path certificate; retain originals and recompute joins.
- classifyLink(from,to,delta=null): restricted structural gate requiring matching frame, epoch, progression, unit, quantity and context. Ordinary opposite-polarity cross-family accepted structurally. Same family requires restricted nonzero Delta descriptor {model:"eccentric-half-wave",amplitude>0,sign:+/-1,eccentricity in (-1,1)}. Cross-family same-polarity unsupported, not universally forbidden. Other model IDs unsupported. Successful gate has geometryVerified:false; does not verify positions, curve existence, Strange Entry, B, inherited plane or full geometric self-reference admissibility.

Caller must assign stable unique IDs and store original records. No collision detection, authenticity or full path proof. Strict ordered domains prevent silent recoding; explicit bridges staged in E02. Experimental schema v0.1; no public UI or deployment changes.

## Verification

Executed core factory and test function in-session twice (reran following guarded main-head mismatch): 7,264 assertions in each run; 600 randomized three-link networks with rectangular domains 2,3,2,4; independent exhaustive join oracle, associativity with ordered provenance, neutral identity, converse, exact queries, roundtrip and invalid inputs. Seed 0x51453031. Groups: {"explicit context retention":1,"determined query":1,"contradiction query":1,"undefined query":1,"ordered provenance":1,"converse provenance":1,"round trip":1,"immutability":1,"input isolated":1,"typed mismatch":9,"missing boundary field":9,"context order mismatch":1,"malformed tuples":6,"malformed contexts":4,"malformed domain":4,"malformed boundary":6,"invalid schema":1,"invalid lineage":1,"link gate ordinary":1,"no geometric identity permission":1,"same family requires Delta":1,"Delta gate only":1,"invalid Delta amplitude":4,"invalid eccentricity":3,"unsupported Delta":1,"unsupported branch":1,"bridge required":1,"exhaustive join oracle":600,"associativity and provenance":600,"left neutral identity":600,"right neutral identity":600,"converse composition":600,"double converse":600,"query exactness":3600}. Standalone Node invocation and CI not verified; no actual performance/RAM claims. Provisional choices: ES modules, ordered label domains, schema and status vocabulary, restricted structural gate. Next E02: exact rational progression and source-preserving frame bridges.
