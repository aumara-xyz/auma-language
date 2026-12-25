# Moving from 20.0 to 21.0

1. **Load** the file named in [CURRENT.json](../CURRENT.json) and check its digest. It is `auma-canon-v21.0.json`, and it is a new, smaller format: `design` holds the pattern, `words` the dictionary, `retired` the dropped spellings, `week` the first seven days. It has no `lessons`, `journey` or `practice`. Those are version 20’s.
2. **Keep the lessons on version 20.** If your app uses the 84 days, stay on [v20.0](../v20.0/auma-canon-v20.0.json). Our own app does.
3. **Go by the number, not the spelling.** Every learned word keeps its `id`. Built words have none: they are made from parts.
4. **Read [changes.json](changes.json).** Five lists:

| List | What to do |
| --- | --- |
| `spelling` | Same word, same number, new spelling. Replace it |
| `merged` | Two words became one. Point the old number to the new word |
| `meaning` | **Look at every sentence by hand.** The word is the same and says something else |
| `new` | Add them |
| `older` | Still understood. Show `now` instead when you teach |

5. **Never say a word doesn’t exist because the list doesn’t have it.** Take it apart first: `python3 v21.0/src/word.py librotano`.
6. **An AI that teaches Auma** says when it guesses, never says `nuna`, and never says anybody has tested this edition. [CLEAR-TALK](CLEAR-TALK.md) has 20 examples.

`swearWord: true` marks four words. There is no age on them.
