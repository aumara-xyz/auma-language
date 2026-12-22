# Auma 19.1

**The hardening edition.** 22 December 2026 · [The Foundation](FOUNDATION.md) · [Dictionary](DICTIONARY.md) · [First conversation](FIRST-CONVERSATION.md) · [Lock](LOCK.json)

One question led this edition: *what will hurt the language later that is cheap to fix now?* Today a word can change in an afternoon. Once people teach each other, it cannot change at all.

**Not done yet.** No learner, listener or native speaker has tested this. The website is unchanged. Two AI reviewers attacked the language separately, and [where they disagree](WHAT-COULD-BREAK.md#where-the-two-reviews-disagree) is written down.

## What changed

- **A foundation that stays put.** [One page](FOUNDATION.md) holds six promises and sixteen rules. Later editions may add to them. They may not reverse them.
- **Five words that insult people elsewhere.** `nasi` → `naska`, `pika` → `mikro`, `linga` → `lisana`, `suko` → `juisi`, `sura` → `furiosa`. [Why](WORDS-ABROAD.md).
- **Three words that were heard as another word.** `odi` → `udito`, `veka` → `ansiano`, `bano` → `toaleta`. These are the last spelling changes. One more, `kona`, is protected and waits for the founder.
- **The holes in the grammar are closed.** What `no` denies. Questions inside sentences. Numbers past a hundred, decimals, clock times and dates. Each rule was checked against all the Auma in the course.
- **Every word shows where to lean.** *sah-LAH-mah*. Always the next-to-last vowel. It never changes a meaning.
- **Every word has a number for life.** Apps can store `A0001` and survive any spelling fix.
- **A gate for new words.** `python3 v19.1/src/new_word.py yourword` compares it with all 1,086 words, as heard by speakers of eight languages. It also refuses a word that only a glide keeps apart from an old one.

The course has 19 new steps, nine of them quizzes, at the end of ten different days. Every older step keeps its day and place. [What could still break](WHAT-COULD-BREAK.md) lists the risks in order.

## The course

| Weeks | |
| --- | --- |
| 1–4 | [First contact](course/week-01.md) · [Finding each other](course/week-02.md) · [Everyday choices](course/week-03.md) · [A shared place](course/week-04.md) |
| 5–8 | [A better question](course/week-05.md) · [Plans and exchange](course/week-06.md) · [Describing absence](course/week-07.md) · [How you know](course/week-08.md) |
| 9–12 | [Relationships](course/week-09.md) · [Making things](course/week-10.md) · [Living together](course/week-11.md) · [In your own words](course/week-12.md) |

Also here: [eight short stories](READERS.md). These guides from 19.0 still apply, except where the Foundation has since decided something they leave open: [conversations](../v19.0/SPEAK.md), [meanings that overlap](../v19.0/SENSES.md), [grammar cases](../v19.0/GRAMMAR.md), [listening](../v19.0/SPEECH.md), [the Garden](../v19.0/GARDEN.md).

## For builders

Start from [CURRENT.json](../CURRENT.json). [Moving from 19.0](MIGRATION.md) takes a few minutes.

```sh
sh v19.1/verify.sh
python3 v19.1/src/coach.py --auma 'tu no debe anda'
python3 v19.1/src/coach.py --number 3500
```

[CC BY-SA 4.0](../LICENSE) covers these files. What you say or make in Auma is yours.
