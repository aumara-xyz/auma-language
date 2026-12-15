# V18 candidate to v19 candidate

**A separate review track.** Keep the active v17 reference and every historical release in place. A v19-aware consumer must select this edition explicitly. No historical training bundle is refreshed. Publication, formal adoption, model training, application installation and moving a learner’s progress are distinct decisions.

## Meaning and identity

- The baseline is `dfe0f89ae7c6200b424c30a5c167eeeb5b1e29e9` in [aumara-xyz/auma-language](https://github.com/aumara-xyz/auma-language). The v18 JSON SHA-256 is `d202bb90de0d45a57a370529f6e945a9e080d712bdbea27b8b07c6bd2005fdf2`. [Validation](VALIDATION.json) records the generated v19 hash.
- Match lexical entries by exact `token` and provenance, never the array position or an English gloss. No token or TTS key changes. The [nine cue edits](speech.json) change the guide a learner sees. Refresh derived sound guides. Keep audio and recognition experiments separate.
- Preserve `canonStatus` including historical labels. An edition-wide candidate flag cannot promote a v18 proposal. Keep protected and sacred senses intact. Never merge a Garden term into production results, score it as standard or train it as a settled answer.
- Use `grammarReference_v19` as candidate teaching guidance alongside inherited `grammarReference_v17`. `model` and `also-valid` apply to the specific interpretation. `repair` supplies a different model. `ask` needs information. `hold` means that the construction is unresolved. Show the distinction to learners. The inherited references and evidence pointers use their named historical editions.
- `practice_v19.senses.reverseLookup` is a facilitator index. Its English keys deliberately lose distinctions. Ask about intended meaning before selecting a word. Do not use this list as an automatic translator.
- Auma can explain, ask and propose. `nuna`, `odi`, `padi` and `intu` describe claimed sources. No wording, voice, lesson answer, inferred preference or community vote executes a consequential action.

## Lesson progress

`migration.json` maps every v18 step using `oldToNew[day][oldIndex]`. Days are 1–84. Indices are zero-based. The list `edits` records changed material and reasons. Each new quiz is appended on its named day. Where a card is needed to interpret another card it may move earlier within the day. Short day ranges in `practice_v19.batches` are half-open. Use the original step map rather than a fixed “next step” offset.

1. Keep the old progress snapshot and its source fingerprint. If the edition does not match, leave progress alone.
2. Map the old step by day and index. Check type and token. Preserve exposure. Offer modified meanings, examples and repaired questions for a new attempt. The second `malu` card is a review. It does not add another dictionary entry.
3. Recompute quiz choices from the new version. Only carry a previous response when the prompt, complete set of answer strings and correct answer string still agree. A stored option number alone must be discarded. Do not credit the new quizzes automatically.
4. `practice_v19.firstCard` points to the first taught example. Reviews are optional and can extend beyond the course. The learner-facing books show a small sample. Recognition-only and pattern entries do not receive word-card recall scores. Do not infer that a learner has mastered a preview.
5. The Day 82 expressive-language section is optional. Keep its vocabulary out of routine recall unless requested. The instructor can still use arithmetic. A production adapter should filter the expressive items and their related quizzes together.

## Rebuilding and undoing a trial

Use `python3 v19.0/src/speech.py` and then `python3 v19.0/src/build.py` after an editorial change. This regenerates the companion speech data and candidate outputs in place. Use the commands in [the index](README.md) to check them. Re-run `python3 tools/v18CandidateCheck.py`, `python3 tools/releaseCheck.py` and `python3 -m unittest discover -s tests` against the unchanged baseline. The older lint does not read `readers-v3.json`. The v19 validator handles those eight readers and supplements the legacy checks.

For a later authorized trial, switch back to the earlier edition and its own progress snapshot to undo the trial. Retain draft feedback only with permission. No live migration, rollback or deployment was performed here.
