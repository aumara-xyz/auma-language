# Moving from 19.0 to 20.0

1. **Load** the canon and readers named in [CURRENT.json](../CURRENT.json) and check their digests.
2. **Rename 46 entries**, forty words and six names built on them, wherever you stored them. The `renamed` map in [changes.json](changes.json) lists them, and each new entry carries its old spelling in `formerly`.
3. **Store the number from now on.** Every entry has an `id`, such as `A0001`. It never changes, even while spellings still can.
4. **Keep lesson progress.** Every 19.0 step keeps its day and index. New steps follow the old ones in the same day. `addedSteps` lists them. A learner who finished a day has still finished it.
5. **Show the lean.** `say` is the sound guide with the strong part in capitals. `pronunciation` is unchanged for every word that kept its spelling.
6. **Teach from the Foundation.** The key `foundation` holds the promises, the rules and the long forms for bad lines. If an older rule disagrees, the Foundation wins.

| Data | What to know |
| --- | --- |
| `practice_v19`, `grammarReference_v19` | Same names and shapes as in 19.0, so existing readers keep working. |
| Case verdicts | `C19-026`, `-055`, `-056`, `-057` and `-103` were `ask` or `hold`. They are now `model`. `C19-109` to `-116` are new. |
| `audience` | New. The value `adults` marks four swear words and thirteen steps of Day 82. Leave them out for younger learners. |
| Quizzes | 384, up from 375. Old answers keep their position. |
| Old spellings from a learner | Understand them, then show the new one. `coach.py --auma pika` does this. |

Auma’s voice needs new recordings for every word in the `renamed` map. Until then a speech engine will read them from the spelling.
