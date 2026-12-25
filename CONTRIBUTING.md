# How to help Auma grow

**You don’t need permission, and you don’t need to know GitHub.** Use a form, write in your own language, and leave names out. Everything here is public.

| What you have | Where it goes |
| --- | --- |
| **A word you made** | [A word I made](https://github.com/aumara-xyz/auma-language/issues/new?template=word-i-made.yml). A word you built from the pieces already counts. We want to know which ones people really use |
| **Something that went wrong** | [This went wrong when I tried it](https://github.com/aumara-xyz/auma-language/issues/new?template=went-wrong.yml). You got stuck, or a word is rude in your language. This helps the most |
| **A word that should go** | [A word should go](https://github.com/aumara-xyz/auma-language/issues/new?template=propose-deprecation.yml) |
| **A mistake in a page, the app or a teacher** | [Report it](https://github.com/aumara-xyz/auma-language/issues/new?template=canon-drift.yml) |
| **An ear for another language** | [Words looking for speakers](v21.0/LOOKING-FOR-SPEAKERS.md) |

How a word gets in, changes and fades: [GROW](v21.0/GROW.md).

## Before you send a brand new word

1. **Try to build it.** `libro` + `-tano` is a library. [The ten pieces](v21.0/MACHINE.md).
2. **Try to say it with two words.** `dolo en kabesa`, pain in the head, is a headache.
3. **Check it:** `python3 v21.0/src/word.py yourword`. It says if the word is free, if it has the soft sound, and what it is one letter away from.
4. **Say it to somebody.** What did they think it meant?

**What doesn’t go in:** an insult to a group of people, and somebody’s brand. Swearing is fine.

## For people who change files

- **Never edit an older edition.** `v13.1` to `v20.0` stay byte for byte. The checks go red.
- **Change the data, not the page.** In `v21.0`, most pages come out of `src/`. Change a file in `src/changes/`, run `sh v21.0/run.sh` and `python3 v21.0/src/lock.py --write`.
- **The [heart](v21.0/HEART.md)** needs Peter’s yes. Those are the ten pieces, the three strengths, the numbers and how you know.
- **Say what you don’t know.** Nobody has tested this edition. Don’t write that anybody has.

```sh
bun tools/aumaCanonLint.ts
sh v21.0/verify.sh
```

You need Python 3.9 or later and [Bun](https://bun.sh). The `docs/` folder, `tools/renderDocs.ts` and `tools/releaseCheck.py` belong to version 17. The [app](app/README.md) belongs to version 20.
