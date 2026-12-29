# AUMA Language Changelog

---

## v21.0: The pieces are back

25 December 2026 · [Edition](v21.0/README.md) · [What changed](v21.0/RELEASE-NOTES.md) · [The rules](v21.0/FOUNDATION.md) · [First week](v21.0/WEEK-ONE.md) · [What is still open](v21.0/OPEN.md)

- Bring back the ten pieces from January: -la, -ra, -na, -ari, -sa, -tano, ma-, re-, no-, ori-. A word you build counts right away.
- Say how you know from the first week on, with rules for passing a claim on. New: `fabulo`, it never happened.
- Spell 7 words another way, give 11 another meaning, add 12, and mark 120 as no longer needed. [The whole list](v21.0/RELEASE-NOTES.md).
- Add a first week, seven pages to try with a friend.
- Add a check that goes red when a core part of the language is dropped or changed.
- Overturn rule 16 of version 20, on the same day it was published.
- `tazga` is the swear word. No word carries an age.
- The 84 lessons, the app and the website are not version 21.

It is an open edition. No learner, native speaker or Deaf signer has tested it.

**Revision 2, 26 December 2026:** 23 everyday words that were missing, like `sepatu` shoe and `takataka` trash. `itino` and `prova` are gone, because they sounded like something else. The rules that had been cut too short are back, [small questions](v21.0/QUESTIONS.md) and [words that sound alike](v21.0/MISHEARD.md) have a page, and 300 everyday sentences were tried by AIs. No person has tried it. [What was mended](v21.0/RELEASE-NOTES.md#mended-the-same-week)

**Revision 3, 29 December 2026:** the whole language is on one page, [AUMA](AUMA.md), with every word by subject. The separate word pages of versions 17 and 21 are gone. No word, meaning or rule changed.

## v20.0: A clean start

25 December 2026 · [What changed](v20.0/RELEASE-NOTES.md) · [Edition](v20.0/README.md) · [The Foundation](v20.0/FOUNDATION.md) · [Migration notes](v20.0/MIGRATION.md) · [What could still break](v20.0/WHAT-COULD-BREAK.md)

- Publish sixteen rules that later editions may extend and may not reverse, and six promises. The first promise, that words keep their spelling, starts only when real people have used the language and Peter Viviani says so.
- Change twelve spellings that are rude or painful in other languages: `sisa` → `heksa`, `fo` → `kuatro`, `kona` → `konviva`, `kani` → `tabera`, `kapo` → `kabesa`, `kura` → `kuidao`, `mui` → `supero`, `itili` → `itino`, `hori` → `horono`, `nudi` → `makarona`, `peli` → `kapelo`, `seki` → `kortea`. Thursday, Saturday, April, June, forty and sixty move with them.
- Change eight more from two earlier reviews: `nasi` → `naska`, `suko` → `juisi`, `sura` → `furiosa`, `pika` → `mikro`, `linga` → `lisana`, `odi` → `udito`, `veka` → `ansiano`, `bano` → `toaleta`.
- Change twenty with a milder problem and a clean replacement: `peto` → `torako`, `peda` → `podia`, `komputa` → `ordenato`, `pajina` → `foliano`, `nusi` → `nosela`, `kolo` → `kuelo`, `koli` → `monteto`, `salo` → `salero`, `fasa` → `visajo`, `kara` → `presioso`, `mota` → `movila`, `buta` → `mantega`, `transo` → `hipnoso`, `sala` → `salono`, `punta` → `pointo`, `lanza` → `jetao`, `dura` → `rigida`, `sita` → `urbano`, `mesia` → `mediao`, `aya` → `autsi`. Meanings stay.
- Make Day 82 an arithmetic day. Keep the four swear words in the dictionary, marked for adults, and leave them out of the app.
- Settle what `no` denies, questions inside sentences, numbers of any size, decimals, clock times and dates.
- Fix the beat on the next-to-last vowel. Show it in every entry. It never changes a meaning.
- Give each of the 1,086 entries a permanent number.
- Add 19 lesson steps, nine of them quizzes. Every v19.0 step keeps its day and index.
- Add a checker for new words and a number converter.
- Rewrite the vision to say only what holds up. Carry learner progress across in the offline app.

No learner, listener or native speaker has tested this edition. The website, voice recordings and model training are unchanged. A draft called 19.1 was never released and is part of this edition. [Where the two AI reviews disagree](v20.0/WHAT-COULD-BREAK.md#where-the-two-reviews-disagree) is written down.

## v19.0 — Auma Lingwa

15 December 2026 · [Locked release](v19.0/LOCK.json) · [Course](v19.0/README.md) · [Migration notes](v19.0/MIGRATION.md)

- Adopt all 138 entries proposed in the v18 vocabulary candidate. The dictionary now contains 1,086 entries. Historical snapshots remain unchanged.
- Publish 13 grammar decisions and 108 examples covering alternate answers, repairs, requests for clarification and unsettled readings. Align nine pronunciation guides with the written forms.
- Add daily partner practice to the 84-day course, with 16 conversation scenes, eight graded readers and 375 quizzes.
- Add tools for comparing meanings, helping teachers look up examples, checking pronunciation and reviewing community proposals.
- Make v19 the default lint target. Keep the v17 renderer and historical validation checks pinned. The [current release record](CURRENT.json) identifies the active edition.

This is a language release. No site migration, model training, live deployment or measured learner outcome is included.

## v18.0 — Vocabulary candidate

1 November 2026 · [Published candidate](v18.0/README.md)

- Keep the 948 v17 entries and propose 138 additions with word cards, checks and a record of open review questions.
- Preserve the candidate as published. The decision to accept these words belongs to v19.

## v17.0 — Clarity and compatibility
**Date:** 2026-10-27 · repository release; site deployment separate

- Preserve all historical releases and 948 lexical meanings; correct passive pronunciation and teaching defects.
- Add versioned schema, grammar reference, reader v2, migration notes, regression checks and deterministic generated references.
- Test only the established Day 58 solo meaning; leave general focus, unsupported global scope/slot and derivation/number decisions open.
- Separate EXPERIMENTAL structured intent/evidence declarations from conversational roots and external permission/provenance verification.
- Bound README claims: source markers do not prove truth, generation does not prove semantics, and live deployment is not established by repository data.

See `v17.0/auma-v17-release-notes.md` and migration notes. Version 17 preparation/publication was authorized; this does not assert individual owner review of every rule.

## v16.0 — The Launch Canon
**Date:** 2026-07-07

- Finalized the v15.1 repair series as the stable launch canon — **the first machine-gated release**: `tools/aumaCanonLint.ts` must pass with 0 errors for any canon to ship
- Repaired all 12 v15-renamed words that still carried the old word's pronunciation + ttsKey (lexicon **and** lesson flashcards)
- Merged the duplicate `malu`; `skirvi` → `skrivi` metathesis repair with antibody
- **Applied the v15 tense freeze to the curriculum** — all seven deprecated tense words (`deja`, `todi`, `pasuna`, `agon`, `nu`, `na`, `justa`) were still being taught; removed, replacements re-homed (`suda`→Day 9, `ankora`/`pasa`→Day 54), antibodies recorded
- Gave lesson cards to the 22 lexicon words that had an introduction day but were never taught (`persona`, `femina`, `viro`, `ensena`, `komprende`, `moneta`, …)
- Closed 16 future-word leaks; day 83 slimmed 52→36 cards (patterns, not memorization); day 84 is now a real 22-question graduation exam
- Lexical dedup: `parla` (speak/talk) vs `pali` (say/tell) differentiated; `despues` → `pos`; `siti` → `tirsta` (breaks the `sita`/`sisa` confusion cluster)
- `teachingMode` (`card` | `pattern` | `recognition`) tagged on every entry; TTS embedded per-entry (no separate TTS lexicon from v16 on)
- **New artifact class — the corpus**: `auma-readers-v1.json`, six graded readers, day-gated and lint-enforced
- Resulting lexicon: **948 entries**, 84 days, 1,464 steps, 354 quizzes, 16 deprecation antibodies
- Training/eval companions remain v13.1-era, pending a v16-native refresh

## v15.0 — Grammar Freeze + Lexicon Repair
**Date:** 2026-07-03 *(published retroactively with v16 for lineage)*

- Froze the grammar (`AUMA_GRAMMAR_FREEZE_v15`): tense/aspect stacking, fronted questions, passive `-ita`→`-iva`, `-ao`/`-tano`/`-isto` derivation, comparison, duration
- ~11 cross-language landmine renames propagated across all 84 days; ~21 human-basics added; 326 quizzes de-biased
- Resulting lexicon: 956 entries. Shipped with hand-edit defects (see v16 notes) — repaired and consolidated in v16

## v14.0 — Assembled Language Release
**Date:** 2026-05-13

- Assembled the current v14 language bundle into one public release folder
- Preserved the base v13.1 canon and added:
  - **144 bridge entries**
  - **24 Paladin entries**
- Resulting assembled lexicon size: **935 vocabulary entries**
- Merged TTS lexicon updated to match the assembled v14 canon
- Added a v14 validation snapshot with counts and assembly status
- Added explicit honesty note that training/eval companions are **not yet fully refreshed for v14**
- Moved carried-forward training/eval artifacts into `PENDING_REFRESH_FROM_V13_1/` to avoid mislabeling them as final v14-native files

At the time of the v14.0 assembly, v13.1 remained the last fully refreshed pretraining and evaluation freeze.

## v13.1 — Profanity Hardening Patch
**Date:** 2026-04-29

- Hardened profanity vocabulary: `feka` (fuck/intense expletive), `skata` (shit), `asola` (asshole), `damu` (damn)
- `feka` no longer means fake/worthless — meaning narrowed to expletive only
- Added `falsa` (false/fake) to replace the old `feka = fake` usage
- Training examples updated to explicitly correct `feka = fake` → `falsa`
- Eval suite extended: hard profanity tests, anti-slur boundary tests
- TTS lexicon updated with `asola`, hard-profane pronunciation notes for `feka` and `skata`

**Cultural rule established:** AUMA allows hard profanity as emotional pressure-release. AUMA does not canonize identity slurs, hate language, or dehumanizing attacks targeting groups.

---

## v13.0 — Pretraining Freeze Base
Initial public pretraining freeze. 767+ canonical tokens, 84-day journey, full lesson system, governance metadata.

---

*Earlier versions (v1–v12) are internal development history and not included in this repository.*
