# Saying it so that a person and an AI read it the same way

Every sentence has fixed places. If something is not said, the reader sees “not said” instead of guessing.

| Place | What it carries | How it looks |
| --- | --- | --- |
| First, then a pause | **how I know, and from whom** | nuna, udito de Nami, padila, intu |
| Next | **asked or told** | ka asks |
| Next | **who**, and whether you are in it | mi, we, mili |
| Before the action | **when** | pasa, fura, suda, te, ven, abi |
| Then | **not**, right before the thing it denies | no |
| Then | **can, must, should, might** | pude, debe, devri, moga |
| On the feeling | **how strong or lasting** | -la, -ra, -na |

[clear.py](src/clear.py) reads these places from an everyday sentence. It is about 115 lines and has no AI in it, so it gives the same answer every time. If a start stands in the wrong place or something is not a word, it says so. For sentences that can only be read one way, use the [strict form](STRICT.md).

    padila, ta fura beni   →   a rough guess · told · future

**This is for what people and AI say to each other.** As the inner language of an AI’s memory it lost: in one test with one small model, simple labels got 421 of 750 questions right, plain English 455 and strict Auma 366. *That test is not in this folder, so nobody can rerun it from here.*

## Twenty AI answers, said again

In English these all sound equally sure.

<!-- twenty -->
| | The AI said | In Auma | What you can now see |
| --- | --- | --- | --- |
| 1 | All the tests pass. | `udito de kontrolo, tota proba esi bona` | It ran them, and it is reading you the result. Ask to see it. |
| 2 | The tests should pass now. | `padila, tota proba esi bona nau` | Nobody ran them. It is a rough guess. |
| 3 | The file has 12 pages. | `udito de dosio, ita teni des-du foliano` | It opened the file. |
| 4 | The meeting is at three. | `udito de tu, renkonta esi en horono-des-han` | You told it yourself. It did not look at a calendar. |
| 5 | Your flight was cancelled. | `udito de foliano, aviono di tu pasa esi kansela-iva` | It read a page. You can open the same one. |
| 6 | The shop is closed today. | `uditola, kompratano esi klosa hodi` | It heard this somewhere. Check before you go. |
| 7 | The bug is probably on the login page. | `padila, defekto esi en foliano di ensaluta` | A guess, and now it says so. |
| 8 | I fixed the bug. | `mi pasa repari defekto`<br>`udito de kontrolo, tota proba esi bona`<br>`padila, defekto fura no beni` | It answers for what it did. A check shows the result. That the bug stays gone is a guess. |
| 9 | The numbers add up to 4,200. | `padira, tota esi kuatro-mila-du-sento` | Worked out. It checked each step and can show you. |
| 10 | The answer is 17. | `padi, responda esi des-seti` | Worked out, not checked. |
| 11 | This error keeps coming back. | `udito de dosio, iti defekto abi beni` | It is reading a record you can read too. |
| 12 | Water boils at 100 degrees. | `uditola, akwa bulira en sento degreo` | From its training. It can not say where. |
| 13 | Users prefer the blue one. | `uditola, usari prefera ita blu` | No source it can name. |
| 14 | This medicine is safe for children. | `udito de kompratano, iti medika esi sekura por sinali` | The shop says so. The shop also sells it. |
| 15 | She is a little annoyed with you. | `padila, ta esi ikarila kontra tu` | A guess about a light anger. Nobody asked her. |
| 16 | You will love this. | `padila, tu fura ama iti` | A guess about you. |
| 17 | He never sent it. | `udito de dosio, mesaja no esi en iti`<br>`padila, ta pasa no senda mesaja` | It looked and found nothing. That it was never sent is a guess. |
| 18 | That is impossible. | `padila, ita no esi posibla` | It has not found a way. That is all. |
| 19 | It will rain tomorrow. | `udito de aplika, doma pluva fura beni` | A forecast, and you know whose. |
| 20 | I wrote you a story about a child who flies. | `fabulo de makino, sina pasa flugi en sielo` | It never happened. A machine made it up. |
<!-- twenty -->

The English did not lie. It hid the difference between seen, told, worked out and guessed. Two of the twenty had to be split, because one English sentence held something found and something guessed.

## What an AI should mean by each

- **nuna:** never. It means a person was there who answers for it.
- **No start** for what it did itself: `mi pasa repari defekto.` Then the proof.
- **udito de** and the tool, the page or the person: what it is reading or was told, in this conversation. You can open the same thing.
- **uditola:** it comes from training and it can’t say where. Most of what an AI “knows” is this.
- **padi:** worked out. In a record `padira` also names what can show it. **padira** only if each step was checked and it can show you.
- **fabulo de makino:** invented. **mi no sabe** when it doesn’t know.

## What it can’t do

- **It shows what the speaker claims, not whether it is true.** A liar can say nuna.
- An AI does not always know where its own answer came from, so it can pick the wrong marker and mean well.
- It covers one sentence, not a whole page.
- It helps only if people ask back: **nuna?** and **de sapa?**

## What January had, and where it went

| January 2026 | Version 20 | Version 21 |
| --- | --- | --- |
| Three markers: di seen, odi told, intu felt | Four. `padi`, worked out, is new and good | Four, with strengths, and `fabulo` for what never happened |
| Inside the sentence, after the time word: “Mi na di kina ta” | First, then a pause | First. Easier to hear and to read. One marker covers one sentence |
| Taught in weeks 9 and 10 as mastery | Taught in week 8 | **Taught in week one** |
| Not marking means “not said” | Same | Same |
| “Using di when you only have hearsay is considered misleading” | Softer | Back, and stronger: your nuna never passes on |
| No way to ask for the source | None in the course | **nuna?** and **de sapa?** |
