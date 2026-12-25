# When two answers fit

**Auma v20.0 · a field guide for teachers and contributors**

“Can you translate *our children are happy*?” Try saying it to your co-parent. Then turn to a visitor who just arrived. In English the sentence stays the same. In Auma one word can change.

| Who is listening? | Auma | What the listener learns |
| --- | --- | --- |
| Someone included in “our” | `sinali di we esi hapi` | You are part of the group I mean. |
| Someone outside that “our” | `sinali di mili esi hapi` | I am speaking about a different group that includes me. |

The v18 Day 57 quiz offered both sentences and accepted only the first. The missing piece was in the prompt. Ask **“Does that include the person you’re speaking to?”** Then switch roles and let the listener explain who belongs.

## Three ways to answer well

[The practice deck](../v19.0/senses.json) offers 50 short checks with 156 bilingual examples. In each group, read the prompt first. Answer aloud before opening the examples. A partner can choose a different example and ask whether your answer would change.

| Response | Checks | Example |
| --- | ---: | --- |
| Select one form | 38 | Ask for the time with `kemo` and the reason with `keno`. |
| Accept any listed answer | 4 | Both `abri libro e legi` and `beta libro e legi` appear in Day 78 for opening a book and reading. |
| Ask for missing information | 8 | A speaker says `mi subi foto`. Ask which way the photo moved. |

For a clarification, give credit for naming what is missing. The speaker may also supply the context and give a conditional answer. A typed match to the teacher’s suggested wording would be a poor test of understanding.

### Five teaching traps

| Situation | What goes wrong | Better practice |
| --- | --- | --- |
| A class sees `ami` and the plural pattern | Someone decodes `amili` as “friends”, reinforced by Day 42 in v18. | Look up the whole word first. `amili` means family. Compare `sina` and `sinali`, an actual registered pair. |
| A speaker needs to book a place | Day 39 in v18 taught the action `rezerva` but used it for the booking itself. | Say `mi rezerva tomo` for booking a house and `mi kansela rezervo` for cancelling a reservation. A pair of words cannot establish a universal vowel-changing rule. |
| A learner needs water | A teacher treats `akwa` as drinking water only, reserving `wata` for every lake and ocean. | Use `akwa` as a broad default. It flows and freezes in the course. The reader uses it around an island. `wata` names water as an element and appears with a lake. |
| A visitor asks the price | Day 78 in v18 rendered `brata` as free of charge. The same entry allows cheap. | Ask `ka preka esi nula?` for “Is the price zero?” |
| A meeting reaches `konsensa` | A summary silently attributes individual consent to everyone. | Report the consensus. Seek a person’s own answer about the specific act. `konsento` means consent, `permisa` permission, and `kira` consciousness or living knowledge. |

### One sky, two speakers

A sees the sky and says `nuna, sielo esi blu`. B is in a room with no windows. B hears A and tells a friend `udito, sielo esi blu`. When B walks outside and looks up, B can report a direct observation. The sky could have stayed blue throughout. **What changed was the speaker’s access to it.**

Try the same exercise with a photograph of yesterday’s sky. Ask which moment the image depicts, who took the photograph, and what the speaker can say about today. Do not force an answer about today from yesterday’s image. For Auma as a teacher, a quoted utterance belongs to its original speaker. When the four inherited source markers do not fit the available evidence, explain that limit in plain language.

## A stress test for dictionary search

A reverse dictionary that returns the first match can quietly choose a meaning for the speaker. The test deliberately loses information. It splits each of the 1,086 English glosses on a spaced slash, lowercases each part, and removes any qualifier starting with a space and an opening parenthesis. It then collects distinct Auma entries by key.

**71 keys point to multiple entries.** These include ordinary English ambiguities like May and may. Each one is a place to check the speaker’s meaning. The test misses synonyms written with different words and almost all sentence-level ambiguity.

| Disposition | Keys | What a teacher should do |
| --- | ---: | --- |
| `contrast` | 34 | Offer context, such as a timepiece (`horlojo`) versus watching (`vela`). |
| `overlap` | 27 | Preserve both readings when the prompt leaves them open. Ask about duration, emphasis or context where useful. |
| `hold` | 5 | Keep the entries. Seek paired examples for *below*, *courageous*, *destiny*, *fruit* and *strength* before inventing a difference. |
| `profile` | 5 | Keep the undated technical extension separate from daily exercises. |

The `reverseLookup` array in [senses.json](../v19.0/senses.json) gives a question or teaching note for each key. Use this array for teacher review. Always check the complete entry in the [v19 vocabulary](../v19.0/auma-canon-v19.json).

## How to test a proposed distinction

Take `fortao` and `fortia`, both glossed with “strength”. Give two speakers the same scene. Ask each for a sentence independently. Swap the words, then ask whether the listener understands a different event, hears an unusual style or sees no difference. Repeat with a different scene. Retain the original utterances and counterexamples with consent. Record disagreements by sense in the [community garden](../v19.0/GARDEN.md). A preference alone cannot establish a rule.

For listening, try `proba` (try) and `prova` (prove) in fresh sentences. Let a listener ask for a repeat before seeing the written forms. Log a request for clarification separately from a wrong guess. Similar spelling alone cannot predict successful conversation. See [speech practice](../v19.0/SPEECH.md).

## Using the data

- `id` names a teaching contrast. `tokens` point to full vocabulary records. A group can include multiple related senses and does not replace a dictionary entry.
- `reviewAfterDay` uses the latest v18 introduction day among the group’s target words and Auma examples. This is a conservative review point because v19 introduces some words earlier. Preserve recognition-only and pattern status. Check the learner’s actual exposure when importing progress.
- `check.mode` is `select`, `accept-any` or `clarify`. An empty answer list requests a human clarification exercise. Do not feed it into a forced-choice grader.
- `evidence` points by zero-based JSON Pointer into frozen v18 lessons, the inherited grammar and [v17 readers](../v17.0/auma-readers-v2.json). Some passages illustrate older teaching errors. Use the v19 examples for current instruction.
- The deck includes words adopted in v19 from the v18 candidate. The guide preserves registered meanings and protected roots. Coverage is selective and learner outcomes remain untested.
