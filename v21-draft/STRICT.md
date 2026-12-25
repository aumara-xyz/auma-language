# Strict Auma: one way to take it apart

Everyday Auma stays loose. **Strict Auma is for what must not be misread:** a record, a promise, a machine’s memory. It is the same words and the same order, written with two habits.

## Habit 1. A hyphen between the pieces

`hapi-ra`, `lero-ari`, `bona-ina`, `ma-lero-ari`. The word itself stays whole, so `lerari` is written `lero-ari`.

> **A word with no hyphen is one word, always. A word with a hyphen comes apart at the hyphens, and nowhere else.**

Out loud, leave a small gap where the hyphen is. Hyphens inside numbers and dates work as they do today.

**Why it is needed.** Of today’s 1,086 words, **211 look as if they carry a piece**, because they happen to begin or end with the same letters. In **39 of them** what is left over is a real word or piece, so a reader could truly be fooled:

| Word | Is | Could be read as |
| --- | --- | --- |
| `noma` | name | no- + ma |
| `mara` | sea | ma + -ra |
| `tana` | ancestor | ta + -na |
| `mano` | hand | ma- + no |
| `mila` | thousand | mi + -la |
| `resta` | restaurant | re- + sta |
| `matina` | morning | ma- + ta, te or tu + -ina |

`vera` looks like one too, but `ve` is no word. `kemo` carries no piece at all. Under the rule none of the 211 is a problem: no hyphen, so it is one word. `noma` is a name. `no-ma` would be the built one.

**In everyday speech** use the same idea by ear: *whole word first*. If the list has the word, it is that word. Only if it doesn’t, take it apart. If two ways are left, ask. Building with one piece on the 801 words that can take one gives 54 forms that sound like another word, such as `sorina` (sorry for good, or the quality of sora). With -sa in place of -ina it is 33.

## Habit 2. One claim to a sentence, every place filled in order

    start,   ask   who   TIME   no   can/must   no   action   what   (en, a, kon … + thing)

| Rule | Why |
| --- | --- |
| **The time word is always there.** `sta` is right now, `abi` is always | It shows where *who* ends and the action begins |
| **no has two places only,** before the action or before can and must | `mi sta no esi hapi` denies it. `mi sta esi no-hapi` says the opposite feeling. Everyday speech blurs these two |
| **di belongs to the thing just before it** | `ami di sina di mi` is a friend of my child |
| **How many and which one come before the thing, describing words after it.** supero, plu and their kind belong to the word after them | `tri pesa granda` |
| **A describing word belongs only to the thing it follows** | In `tomo e arbo granda` only the tree is big |
| **di mi e sina** is “of me”, and then “and a child” | For a friend of us both, say `ami di mi e ami di sina` |
| **Words like mi, tu, hodi, yesta and kosa stand alone** in their place | `mi pasa beni en yesta.` |
| **Questions:** sapa, kosa and kwanto stay where the answer would go. kemo, keno, ketu and komo go in front, where ka goes | `tu sta koka kosa?` `kemo tu fura beni?` |
| **e or o, not both in one place** | “tea and rice or soup” has two readings |
| **en, a, kon and the others belong to the action** | “I saw the man with the telescope” can’t happen. With an action in -iva, `par` names who did it |
| **No ke.** Two claims are two sentences | Each gets its own start |
| **Only a name has a capital** | It is never mistaken for a word |
| **No no- on ama, konfida, respeta, spera, ami. No -ina on a word in -i** | The same limits as in the [machine](MACHINE.md) |
| **`ama-la`, not `amala`** | Version 20 has amala, amara, amana and sanatano with other meanings. With the hyphen it is always the new one |

    udito de Ravi, de Nami, iti ponta te rompi.
    padi, tu sta debe no anda.        you must not go
    padi, tu sta no debe anda.        you don’t have to go

A sentence that breaks a rule is **refused, with the reason.** It is never guessed.

    python3 v21-draft/src/strict.py "udito de Ravi, de Nami, iti ponta te rompi."

## What was tested

- Every word that can take pieces, with every mix of pieces, about 75,000 forms. Each came apart into exactly what went in, and no two were written alike.
- 20,000 random sentences. Each was taken apart and put back together, and came out the same, letter for letter. A fresh tester threw 1.5 million more at an earlier version: no two sentences ever came out with the same parts.

## What it can’t do

- **It fixes how a sentence comes apart, not what a word means.** `pasa` still means past and nothing here says how long ago.
- It can’t say everything in one sentence. “If”, “because” and “I know that” become two sentences, and the link between them is lost for now. **That is its biggest gap as a memory form.**
- **It can’t see an action word in the wrong place.** `mi sta voli tabera pano`, I want to eat bread, is read as wanting a thing called tabera. The dictionary doesn’t say which words are actions. **Marking that for all 1,086 words is the next job** before a machine can lean on this.
- **How something is done has no place yet.** `mi pasa anda rapida` is read as walking a thing called quick.
- No commands, no “more than”, no numbers with a decimal point, no `uno-uno`.
- `ta` can point at two people. Strict Auma does not say which. Use the name.
- It is written first. The gap for a hyphen is easy to swallow out loud.
- Only a program has used it. No person has.
