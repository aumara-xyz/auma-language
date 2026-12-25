# Strict Auma: one way to take it apart

> **A page for machines and records, not a step for learners.** Nobody has to learn this to speak Auma.

Everyday Auma stays loose. **Strict Auma is for what must not be misread:** a record, a promise, a machine’s memory. It is the same words and the same order, written with two habits.

## Habit 1. A hyphen between the pieces

`hapi-ra`, `lero-ari`, `bona-sa`, `ma-lero-ari`. The word itself stays whole, so `lerari` is written `lero-ari`.

> **A word with no hyphen is one word, always. A word with a hyphen comes apart at the hyphens, and nowhere else.**

Out loud, leave a small gap where the hyphen is. Hyphens inside numbers and dates work as they do today.

**Why it is needed.** Of the 1,095 words here, **265 look as if they carry a piece**, because they happen to begin or end with the same letters. In **36 of them** what is left over is a real word or piece, so a reader could truly be fooled:

| Word | Is | Could be read as |
| --- | --- | --- |
| `noma` | name | no- + ma |
| `mara` | sea | ma + -ra |
| `tana` | ancestor | ta + -na |
| `mano` | hand | ma- + no |
| `mila` | thousand | mi + -la |
| `resta` | restaurant | re- + sta |
| `tasa` | cup | ta + -sa |

`vera` looks like one too, but `ve` is no word. `kemo` carries no piece at all. Under the rule none of the 265 is a problem: no hyphen, so it is one word. `noma` is a name. `no-ma` would be the built one.

**In everyday speech** use the same idea by ear: *whole word first*. If the list has the word, it is that word. Only if it doesn’t, take it apart. If two ways are left, ask. Building with one piece on the 809 words that can take one gives 33 forms that sound like another word, such as `kesari` (keso or kesi, and -ari).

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
| **How many stands outside no** | `tota proba sta no esi bona` none of them is good. `kelka proba sta no esi bona` some are, some aren’t. That is also how you say “not all” |
| **no with e is neither. no with o is refused** | `mi sta no teni teo e kopi` |
| **A joined list means each one.** A number in another place is refused | “Two loaves to Nami and Ravi”: two, or four? Say it in two sentences. `we pasa kompra du pano` is two in all: we acts as one group |
| **One how-many word to a claim,** and no never beside nobody or nothing | “All friends saw some photos”: the same photos? Two sentences |
| **One number to a thing** | `des seti pesa` is refused. 17 is `des-seti` |
| **A clock time is the hour, then the minute** | `en horono-seti minuta-tri-des`, 7:30. Hour 40 is refused. If it leaves the conversation, add the date and the place |
| **Only a describing word can describe** ([describe.txt](src/describe.txt)) | `supero bona ami` and `ami libro` are refused |
| **padi-ra names what can show it** | `padi-ra de dosio Proba-Log`. Without that, say padi |
| **e or o, not both in one place** | “tea and rice or soup” has two readings |
| **en, a, kon and the others belong to the action** | “I saw the man with the telescope” can’t happen. With an action in -iva, `par` names who did it |
| **One source at a time:** one name, one tool, or `persona` alone. No two names joined, no crowd, no tu | `udito-ra de Lumi e Tavo` is refused |
| **A name has a capital, keeps to one alphabet and is never a start.** If it is also a word, `persona` goes in front | Nami with one Russian letter in it is somebody else. `de persona Vera` |
| **korigo is followed by the exact claim it takes back** | `korigo, nuna, ponta te rompi.` Alone it could mean any of forty |
| **`sen-tempo`** in the place for time: nobody said when. **`no pali,`** as a start: I’m not saying how I know | Nobody has to make something up to be strict |
| **Two claims are two sentences,** and a link can join them: porke, enton, bado, ke, si | See below |
| **Only a name has a capital, and a name is one piece of text:** `Ana-Maria-Silva` | You see where a name starts and where it ends. `Ana de Souza` is Ana, from Souza. The name is `Ana-de-Souza` |
| **A word keeps its last vowel before -ari** | `legi-ari` reads, `legu-ari` works with vegetables. In speech both are legari, so say `persona di legu` for the second |
| **no- only on words that describe,** and never on ama, konfida, respeta, spera, ami | The same limit as in the [machine](MACHINE.md) |
| **`ama-la`, not `amala`** | Version 20 has amala, amara, amana and sanatano with other meanings. With the hyphen it is always the new one |

    udito de Ravi, de Nami, iti ponta te rompi.
    padi, tu sta debe no anda.        you must not go
    padi, tu sta no debe anda.        you don’t have to go

A sentence that breaks a rule is **refused, with the reason.** It is never guessed.

    python3 v21-draft/src/strict.py "udito de Ravi, de Nami, iti ponta te rompi."

## Linking two claims

A link stands at the very front of a sentence: `porke` because, `enton` so, `bado` even so, `ke` what was said or known, `si` if.

1. **A sentence with no link starts clean.** Whatever came before is closed.
2. **porke, enton, bado and ke join the sentence just before,** and nothing else.
3. **After ke you are inside what was said or known. After si you are inside what is only supposed.** ke lasts until a sentence with no link. An if lasts until its enton is done, and what follows is claimed again. Nothing inside is claimed by the speaker. **So in a record you can’t put ke after your own “I know” or “I say”.** That would hide your claim. Say it by itself, with its start.
4. **Every si is closed by an enton.** Several si in a row all have to hold.
5. **`tari`, would, stands in every part of an if or in none.** With it the if says that it is not so, and so does an enton with tari and no. That is a claim, so about anybody but yourself it needs a start: `si udito de Lumi, Nami pasa tari no furti moneta` says that Nami did, and that Lumi told you.

        mi sta spera. ke tu fura beni.                       I hope that you will come.
        si pluva fura beni. enton mi fura no beni.           If it rains, I won’t come.
        si mi sta tari teni tempo. enton mi fura tari beni.  If I had time, I would come.
        si mi fura teni tempo. enton mi fura beni.           If I have time, I will come.
        Nami pasa pali. ke ponta pasa rompi. porke pluva pasa beni.      The “because” is Nami’s.
        pluva pasa beni. enton Nami pasa pali. ke ponta pasa rompi.      Now it is mine.

Claude found this in the review. I wrote the rules out twice in two different ways and compared them on every pattern of up to seven sentences, 335,922 of them. 32,212 are allowed and each has one reading. The rest are refused. **Not tested: whether people can follow it out loud.**

**A wish** opens with `moga` and is about what is to come: `moga tu fura esi sana.` It claims nothing. It can still hint at something, like “may Nami not steal again”, and no rule sees that.

## A record: many sentences, many speakers

A single sentence can’t show who is talking. A record can. Each line says what the speaker is, a person, an ai or a tool.

    person Nami: nuna, ponta te rompi.
    ai Oriel: mi pasa dele foto di Nami. udito de logio, foto sta esi dele-iva.
    ai Oriel: udito de foliano, du « ponta te rompi. tu sta debe senda moneta. »

- **Every claim has a start,** so a line that is cut out still shows how it is known. Only what the speaker did or feels needs none.
- **An ai or a tool can’t say nuna,** and can’t say it was somewhere, or saw, heard or felt something, without naming a tool that can.
- **What an ai did, it says itself.** The record puts beside it what a tool says next about the same thing, or “nothing yet”. **It can’t check that the one shows the other.** A person has to look.
- **A quote opens with « and closes with »,** and says first how many sentences it holds. The words inside belong to the page, orders included. If somebody cuts a sentence out, or a page tries to close the quote and speak as the reader, the count is wrong and the record is refused.
- **korigo** must match a claim the same speaker made.

        python3 v21-draft/src/record.py notes.txt

**What it can’t see:** whether the name before the colon is real, whether an ai says it is a person, or whether any of it is true. A quote holds strict Auma only. Other text stays in its own file.

## What was tested

- Every word that can take pieces, with every mix of pieces, about 63,000 forms. Each came apart into exactly what went in, and no two were written alike.
- 20,000 random sentences that keep the rules. The generator makes them blindly, and strict refused more of them than it took. Each was taken apart and put back together, and came out the same, letter for letter. The rules about meaning have tests of their own, one for each example in the reviews. A fresh tester threw 1.5 million more at an earlier version: no two sentences ever came out with the same parts.

## What it can’t do

- **It fixes how a sentence comes apart, not what a word means.** `pasa` still means past and nothing here says how long ago.
- **It knows which words describe, and not yet which are actions.** `mi sta voli tabera pano` is refused now, but `mi sta voli tabera` is still read as wanting a thing called tabera. I marked about 130 describing words by hand, so check the list.
- **How something is done has no place yet.** `mi pasa anda rapida` is refused.
- No commands, no “more than”, no numbers with a decimal point, no `uno-uno`.
- `ta` can point at two people. Strict Auma does not say which. Use the name.
- It is written first. The gap for a hyphen is easy to swallow out loud.
- Only a program has used it. No person has.
