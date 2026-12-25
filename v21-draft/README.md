# Auma 21, draft

> **Draft, open for review.** No learner, no native speaker and no Deaf signer has tested any of it. [Version 20](../v20.0/README.md) is still the one in use: its lessons, app and dictionary have not changed.
>
> **Want to help? Try to break it.** [ONE-PROMPT-FOR-EVERYONE](ONE-PROMPT-FOR-EVERYONE.md) is the draft on one page, as four AIs got it on 25 December 2026. Some of it has [changed since](REVIEWS.md). Tell us what you find in an [issue](https://github.com/aumara-xyz/auma-language/issues/new/choose).

Peter made Auma and decides what goes in. An AI wrote these pages with him, so “I” here is the AI.

**Not taught yet.** Version 20 stays as it is until Peter says otherwise. If this is accepted, it overturns version 20’s rule 16 (a word is only Auma if an edition lists it), which was a promise not to turn rules around. It also changes rule 4 (`iti` can join a word), rule 8 (`kemo` and `keno` go, if Peter ever takes the grid, one table for who, what, where and when) and the meanings listed at the end of [MACHINE](MACHINE.md).

Auma was built so that you learn a small piece once and use it everywhere. Between 1 January and 22 March 2026 those pieces fell out of the rules, and no file says why. This draft puts them back at the centre.

**The whole idea in one line: a word, plus ten small pieces, plus how you know.** Version 20’s three written endings stay as they are: -iva for done to, -imo for first and second, -li on six words.

## The layers

You can stop after any layer and already speak. The next one adds depth and changes nothing below it.

| | Layer | What is in it | What you can newly say |
| --- | --- | --- | --- |
| 1 | **Speak** | who, does, what. mi, tu, ta, we, mili. ka asks, no denies | mi ama tu. ka tu beni? |
| 2 | **Feel** | -la light, -ra deep, -na lasting | mi amara tu. mi esi hapila. |
| 3 | **Count** | twelve words, zero to 999. Days and months come free | des-seti. dina-tri. mensa-des-du. |
| 4 | **Say how you know** | `pasa` for what is past, nuna, udito, padi, intu, and de for who told you. Later the same three strengths | udito de Nami, ponta te rompi. nuna? de sapa? |
| 5 | **Build** | -ari, -sa, -tano, ma-, re-, no-, ori- | malerari, lerotano, nosana, orisana |
| 6 | **Point and connect** | time words, ke, si, porke, and the grid if Peter takes it | mi sabe ke tu fura beni |
| 7 | **Hand it on** | passing on a claim without making it bigger, taking one back | udito de Ravi, de Nami. korigo. |

**For machines, not for learners:** [STRICT](STRICT.md), the same words with every place filled, for records that must not be misread.

**Beside the voice:** [HANDS](HANDS.md), a sign for each piece, 37 in all. *Not a sign language. Deaf signers need to check it before anyone teaches it.* And the flip, a game, in [IDEAS](IDEAS.md).

A first week reaches layer 5 and the first words of layer 6. See [WEEK-ONE](WEEK-ONE.md).

## The pages

- [MACHINE](MACHINE.md): the ten pieces, the order, and what goes wrong
- [FEELINGS](FEELINGS.md): every feeling word with its three strengths
- [COUNT](COUNT.md): how far the pieces go on today’s 1,086 words
- [KNOWING](KNOWING.md): the starts, who told you, and passing it on
- [STRICT](STRICT.md): the form that comes apart one way only, for people and machines
- [HANDS](HANDS.md): a hand sign for each piece, not to be taught yet
- [CLEAR-TALK](CLEAR-TALK.md): people and AI reading a sentence the same way, with 20 examples
- [SOUND](SOUND.md): getting back to one consonant, one vowel
- [IDEAS](IDEAS.md): six new ideas, each tested, each with a verdict
- [HEART](HEART.md): what may never be dropped again, and the test that guards it
- [MISSING](MISSING.md): everything else from January, for Peter to keep or let go
- [DUEL](DUEL.md): 70 words that changed meaning since January, each with a pick
- [REVIEWS](REVIEWS.md): what four other AIs found on 25 December 2026, and what was done with each finding
- [OFFER](OFFER.md): spellings that wait for Peter, ready and not switched on
- [LOCK](LOCK.md): what stands between this draft and version 21
- [DAY-ONE](DAY-ONE.md): the first day, to try with a friend
- [GROW](GROW.md): how the people who speak it can shape it
- [BACK](BACK.md): would, even so, at last, right?, may you
- [HOLES](HOLES.md): twelve ideas that had no word, and what to say for ten of them
- [HISTORY](HISTORY.md) and [ESPERANTO](ESPERANTO.md): the evidence
- [truth/](truth/TRUTH.md) and [hands/](hands/HANDS.md): the two full studies, with their sources, tests and pictures

## Try it

    python3 v21-draft/src/machine.py hapira
    python3 v21-draft/src/machine.py --all sana
    python3 v21-draft/src/clear.py "padila, ta esi en tomo"
    python3 v21-draft/src/strict.py "mi sta esi no-hapi-la."
    python3 v21-draft/src/heart.py
    python3 -m unittest discover -s v21-draft/tests
    sh v21-draft/run.sh

The folder needs nothing else. `base.json` holds what the scripts use from version 20, with a small repair of 20 (“20.1”: the swear word is `tazga`) that waits on its own.

## What this draft is not

The lessons, the app and the dictionary are still version 20. The softer words are offers, not changes.
