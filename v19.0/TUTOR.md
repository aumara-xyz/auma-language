# Teach one exchange at a time

**Day 3 · A visitor joins two travelers.** Say `mili esi bona` to the visitor. Ask, “Are you in that group?” Now invite the visitor to join it. One good change is `we esi bona`. Check the visitor’s understanding before showing the English. The learner can play both roles.

If someone asks to translate *we* without that story, first ask whether the listener is included. Both answers can be good in different situations. If somebody says `kesi`, stop. An invitation to practice never implies permission to send a message, save a transcript or share an answer.

## Fetch the public lesson

From the repository root, with Python 3.9 or later, run one of these commands.

```sh
python3 v19.0/src/coach.py --lesson 3
python3 v19.0/src/coach.py --english we
python3 v19.0/src/coach.py --auma 'tu no debe anda'
python3 v19.0/src/coach.py --review 30
```

The first three commands return JSON. The fourth runs a local, interactive review. No accounts, network access, progress store or model are required. The lookup is exact and bounded. A missing match calls for context. It is insufficient evidence of an error.

| Lesson field | How to use it |
| --- | --- |
| `edition`, `canonSha256`, `record` | Match the active edition and bytes in [CURRENT.json](../CURRENT.json). Resolve `day-01` through `day-84` locally, including when a lesson is closed. |
| `sets` | Read each set as an array of `{source, step}` pairs. Pointers such as `/lessons/3/0` refer to the pinned JSON. Offer one prompt at a time. Keep answers and explanations hidden until the learner tries or requests help. |
| `previews`, `scenes` | Gloss a borrowed phrase. A preview is an aid, never a mastery requirement. Some days have no extra scene. |
| `partner`, `partnerSource` | Offer the task. After a reply use `listenFor` to ask what got through. Show a model only as an example. Use `swap` to try a changed situation. |
| `review`, `guidance` | Use the short sample during a lesson. A teacher can select individual items from the longer schedule. An incomplete session can resume later. |

Day 82 defaults to arithmetic. `--include-strong-language` opts into the extra material for the requested lesson or review. A host should preserve that choice when selecting other content. A teaching record contains answer keys. Send a practice partner only the record ID, edition, digest and chosen role after agreement, so they can resolve their own copy.

## Teach from the edition even when a model is available

1. Retrieve the requested public lesson. Check any term against its whole registered form. Give the model only the relevant portion and ask it to reference the source pointer. Verify the reference locally.
2. Use the [grammar cases](GRAMMAR.md) to separate a model, a valid alternative, a repair, a clarification and an unresolved construction. Ask before correcting who is included, the direction of exchange, obligation or the source of a claim. Avoid assigning a score to an unresolved reading.
3. Give the learner one change they can try. Ask them to change a person, time or object, then check whether their partner noticed. If the meaning changed accidentally, repair that single difference.
4. If the model is unavailable or cites another edition, fall back to the local task and example. Keep proposed forms in the [Garden](GARDEN.md). A report of usage cannot update the dictionary.

A model can learn a teaching style independently of retrieving current vocabulary. Evaluate each model version on unseen role changes and misunderstandings. Keep test cases out of any training split. Assess how often the model asks for missing context, accepts a legitimate alternate answer, and corrects a genuine misunderstanding. A perfect score on copied lesson prompts tells us little about these abilities. This release includes no trained model and grants no access to conversations or learner data.
