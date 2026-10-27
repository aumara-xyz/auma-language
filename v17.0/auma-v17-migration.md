# v16 → v17 migration

Base: `823a422ba59e0971d17d954a677454f134a66d04`. v16 and earlier release directories are preserved as shipped. This release does not perform or attest a site migration or deployment. Repository publication and consumer deployment are separate.

## Data loading

New canon path: `v17.0/auma-canon-v17.json`; new readers: `v17.0/auma-readers-v2.json`. Validate against the matching schemas. `grammarReference_v17` is the active v17 reference; `grammarFreeze_v15` remains byte-equivalent historical data, and older changelogs/sourceVersion fields retain provenance. Do not mass-rename entry lineage. The top-level version and track refer to v17; historical training/eval artifacts are not v17-native.

The lexicon remains 948 entries with the same token meanings, introduction days, protected flags and teaching modes. The sole lexicon value correction is `-iva` pronunciation `ee-tah → ee-vah`, following the existing /v/ policy. Rebuild cached TTS for that entry and the corrected `skrivi` card; harmonized `ankora` card syllable boundaries now agree with its lexicon entry. No root or sacred/protected meaning is reassigned. Quiz correctIndex values are unchanged; consumers must preserve index mapping if they shuffle options.

## Teaching corrections

Carry the verified v16 correction candidate forward: `skrivi`; Day 30 bird `avi` rather than spirit `spirito`; Day 58 six overt tense/aspect particles, contextual unmarked tense and `pasa` Day 54; Day 76 replaces a thirsty/safe mistranslation with the literal already-taught “not good for children.” Add `plu` to the Day 47 comparative; teach negation meaning pairs as registered vocabulary, not an invented universal `no+question` derivation; remove the incorrect scope claim; replace equivalent Day 81 distractors; translate reader r1 `anke` as too, not again (which would require later `ankora`). Correct the island's `bona` gloss to good. Replace whole-canon mastery claims with course completion and practice language; preserve the 76 recognition entries as recognition, not silently taught cards.

## No new solo focus convention

The Day 58 quiz now asks only for the established vocabulary meaning `solo = only / just`. Its existing broad card gloss remains unchanged. The old explanation incorrectly asserted subject focus for `mi solo voli akwa`, but the source does not establish a complete replacement focus rule. v17 therefore removes that claim without adopting a new positional convention. General solo focus, including its interaction with other markers, remains under open issue G17-01. No owner acceptance of a novel focus rule is asserted or required by this release.

## Reference boundaries

Wh-subjects occupy the subject slot; other wh-words front the questioned constituent without duplicating it. Existing copular questions remain attested forms, not evidence for a universal inversion rule. Unmarked tense is contextual, with present a usual default; `yesta` and `doma` can locate events without a tense particle. Plain negation, no+modal+verb and tense+aspect+verb are attested; their combination into a total order is open. Registered derivations remain valid; no unrestricted final-vowel deletion, arbitrary love-family suffixes or automatic canonization of coined words is introduced. `ambi ami` and reader bare-noun uses remain valid; obligatory plural/number agreement is not imposed.

Large-number scale/recursion and decimal syntax remain open rather than silently assigning a short-scale convention. Root-proximity and sense-boundary council questions remain listed under G17-05. A future normative decision needs examples, rationale and migration of its own.

## Machine-profile separation

The intent/evidence profile is a separate **EXPERIMENTAL** specification. Do not infer execution authority from Auma words, source labels or a schema pass. Old `di/nuna/moga/nevidi/pasuna` machine readings are not compatible by token substitution. The profile requires externally verified provenance and permissions before any future trusted operational use; this release does not implement those mechanisms. No historical/private PDF or patent text is distributed here.

## Validation limits

Run `python3 tools/releaseCheck.py`, `python3 -m unittest discover -s tests -v` and `bun tools/aumaCanonLint.ts`. The test suite includes schema positive/negative cases, semantic regression fixtures, vocabulary/reader day gates, history hashes and deterministic references. Structural success does not prove every translation, grammar judgment, model answer, evidence assertion or permission true. v13.1 training/eval companions remain historical; produce a separately validated v17-native training release before fine-tuning.
