# Auma Lingwa · 19

**A language you can repair together**

[Locked release](LOCK.json) · 15 December 2026 · [Dictionary](DICTIONARY.md) · [Auma tutor](TUTOR.md) · [Upgrade from v18](MIGRATION.md)

Two people can speak beautifully and still walk away with different plans. Try saying “we’ll go tomorrow” to a visitor. Is the visitor coming? In Auma, `doma we anda` includes the listener. `doma mili anda` leaves them out. One question before translating can save a missed meeting.

[Read the findings](RED-TEAM.md) · [Start speaking](FIRST-CONVERSATION.md) · [Read with a partner](READERS.md) · [Propose a change](GARDEN.md)

## What changes in this edition

- **Protect meaning.** Thirteen focused grammar decisions and 108 worked contrasts distinguish a clear model, another good answer, a repair, a question to ask and an unsettled form. The [grammar](GRAMMAR.md) explains how to respond to each.
- **Practice the conversation that goes wrong.** [16 scenes](SPEAK.md) contain 70 turns, changes of speaker, 35 model replies and 16 contrasts. Eight graded readings include new stories about choosing the right entrance and agreeing when to meet.
- **Teach the difference.** The [sense guide](SENSES.md) pairs 50 groups of easily confused meanings with 156 examples. In eight tasks the best response is to ask for context. The [speech guide](SPEECH.md) includes scripts for listening tests.
- **Keep the language recognizable.** All 1,086 spellings and meanings carry forward. Nine pronunciation aids change. The 138 v18 proposals enter the vocabulary. The original status and day remain in the record. The community examples live outside the vocabulary.
- **Repair the learning sequence.** 404 inherited steps receive editorial changes. We moved 67 cards earlier, including “repeat” and “stop” on Day 1. There are 375 quizzes, including 21 new ones. A learner can revisit each of 984 distinct card entries after one, seven and 21 days. These are starting intervals to test, with no claim about an optimal schedule.

## The twelve-week course

Start with the [conversation sheet](FIRST-CONVERSATION.md). You can point to a phrase before you know how to build it. The weeks introduce the parts in order. Each day has at most two sets of up to eight cards. Pause after a set if you need to. The small circle ° marks a word adopted from v18.

**Close the page before checking your answer.** Try the daily exchange by text or voice, with a friend or by playing both parts. After the first reply, swap roles and change one detail. At each seventh-day checkpoint, ask the listener what they understood before revealing the model. A useful correction repairs a misunderstanding. It need not reproduce the model word for word.

| Week | Days | Try this with another person |
| --- | --- | --- |
| [01 · First contact](course/week-01.md) | 1–7 | Introduce yourself, offer water, decline bread, change who “we” includes. |
| [02 · Finding each other](course/week-02.md) | 8–14 | Locate a place, ask for help, let someone know you did not understand. |
| [03 · Everyday choices](course/week-03.md) | 15–21 | Order food and describe a walk with family. |
| [04 · A shared place](course/week-04.md) | 22–28 | Follow directions and distinguish a possession from something you are holding. |
| [05 · A better question](course/week-05.md) | 29–35 | Find out who, what, when and why. Request a repetition. |
| [06 · Plans and exchange](course/week-06.md) | 36–42 | Ask a price, make a booking and change a plan. |
| [07 · Describing absence](course/week-07.md) | 43–49 | Say what is missing and distinguish agreement from understanding. |
| [08 · How you know](course/week-08.md) | 50–56 | Compare measurements and separate what you saw from what someone told you. |
| [09 · Relationships](course/week-09.md) | 57–63 | Speak about belonging, consent, care and the pace of an action. |
| [10 · Making things](course/week-10.md) | 64–70 | Stop, repair and describe a transfer with a clear direction. |
| [11 · Living together](course/week-11.md) | 71–77 | Say when you are uncertain and explain a misunderstanding. |
| [12 · In your own words](course/week-12.md) | 78–84 | Retell a story, use a calendar, check a calculation and try a new situation. |

Day 82 includes an optional strong-language section. The weekly pages revisit 583 different words across the 84 days, including all 138 additions. The full recall schedule follows the last card through Day 104. Day 105 is an empty buffer. Use a fresh situation as the final check. There is no automatic certification of proficiency.

## For teachers and builders

The [canon JSON](auma-canon-v19.json) contains the course, lexical data, grammar cases, practice scenes and recall schedule. [Readers](readers-v3.json), [speech](speech.json) and [community drafts](garden/examples/) have their own files. Read [migration notes](MIGRATION.md) before using the data. The [validation summary](VALIDATION.json) describes bounded checks. The language release changes no running app, progress record or external model.

From the repository root, using Python 3.9 or newer and Bun for the inherited lint, run the following.

```sh
sh v19.0/verify.sh
python3 v19.0/src/coach.py --lesson 3
python3 v19.0/src/coach.py --english we
python3 v19.0/src/coach.py --auma 'tu no debe anda'
python3 v19.0/src/coach.py --review 30
python3 v19.0/src/garden.py
```

The offline coach recognizes exact examples and index entries. It cannot evaluate arbitrary sentences. See [the trial plan](RED-TEAM.md) before collecting feedback. No learner results or spoken-language validation are claimed.

Adapted from [AUMA Language](https://github.com/aumara-xyz/auma-language). Version 19 adds teaching decisions, examples, course repairs, original stories and review tools. The project’s [CC BY-SA 4.0 license](../LICENSE) applies.
