# The machine: one word, ten pieces

## The rule that fits on a card

> **-la light, -ra deep, -na lasting.** Add it to the end of any feeling.

## The ten

| Strength | Builders | Fronts |
| --- | --- | --- |
| **-la** light | **-ari** someone who | **ma-** make it so |
| **-ra** deep | **-sa** the quality of | **re-** again |
| **-na** lasting | **-tano** the place of | **no-** the opposite |
| | | **ori-** back to how it was |

**Order:** front, word, strength, builder. At most one of each. So `ma` + `lero` + `ari` = `malerari`, teacher. The front piece goes on first, so `nohapila` is a light unhappiness, not the opposite of pleased.

**Joining:** a front piece changes nothing. If it ends in the vowel the word begins with, keep a hyphen and leave a small gap: `ma-akurata`, `no-olvida`. **-ari** takes the place of the word’s last vowel: `lero` → `lerari`. Everything else is simply added: `bona` → `bonasa`. **No exceptions.**

**The law:** *Learn a piece once, use it everywhere it makes sense. A built word is good Auma even if no list has it.* January said it like this: “Suffixes are productive and valid even if derived forms are not explicitly listed.”

## One word, taken all the way

`sana` healthy. January used it both ways: “to heal” in the dictionary, “healthy” under ori-. Version 21 picks healthy.

| | |
| --- | --- |
| **nosana** | ill |
| **masana** | heal someone |
| **orisana** | get well again |
| **sanasa** | health |
| **sanatano** | hospital |
| **masanari** | doctor |
| **sanana** | healthy through and through |

Seven words, nothing new to memorize. One word can make up to 80 forms by rule. Most of those nobody will need.

## Where the strengths may go

1. **Feelings and bonds:** always. That is their home. 31 of them are written out in [FEELINGS](FEELINGS.md). January had 12.
2. **How you know:** new, see [KNOWING](KNOWING.md).
3. **Words that describe:** safe. `varmala` lukewarm, `varmara` boiling hot, `rapidara` lightning fast.
4. **Things and actions:** not a rule yet. `pluvala` for drizzle is lovely, but `monta` + light could be a small mountain or a light one. Let people try it.

Endings in -a, -i, -o and -u all work the same way. Nothing drops: `sereni` → `serenira`, `timio` → `timiora`, `konfu` → `konfula`. The beat moves to the vowel just before the ending: ha-PI-ra.

## What goes wrong, and what version 21 does

**1. -ina became -sa, on 25 December 2026.** `hapi` + `-ina` came out as `hapina`, the same as `hapi` + `-na`, and so did every other word in -i. Now `hapisa` is happiness and `hapina` stays content for good. Japanese uses -sa for exactly this job.
- **What changes:** `bonina` → `bonasa` goodness, `belina` → `belaosa` beauty, `sabina` → `sabesa` wisdom, `sanina` → `sanasa` health, `fortina` → `fortasa` strength. Everything else built with -ina follows the same way.
- **What it cost:** -ina was in January’s design, and it was Peter’s sound. He left the choice to us. The swap is commit 459d80c. Later changes touch the same pages, so undoing it takes some work by hand.

**2. -la and -ra sound close to many Japanese and Korean speakers,** and -la and -na to many in southwest China. Peter’s call: they stay. What a learner gets told: the sentence usually shows it. If it matters, say it with a word, `poka` a little or `supero` very. In the first week, say -ra long: hapiraaa. On how you know, a mix-up does matter. See the last lines of [KNOWING](KNOWING.md).

**3. Words that split two ways.** Of the 835 words left to learn that can take a piece, one piece gives **34 forms that sound like another word** ([clash.py](src/clash.py)). With -ina it was 54. Most are words nobody builds (`kokari`, coconut person or cook). `legari` is a reader, and also somebody who works with vegetables. **When two built words fall together, the more common one keeps the short form and the other is said in full:** `persona di legu`. Real ones: `librari` could come from book or free, `amari` from love or friend, and `amila` (someone I know) is one vowel from `amala` (love ya), so `ami` is off the list of feelings. When it must be exact, use the [strict form](STRICT.md).

**4. no- and no sound the same.** `ta esi noami` they are an enemy, `ta esi no ami` they are not a friend. That can do harm. **So put no in front of esi:** `ta no esi ami`, `iti no esi bona`. That can’t be heard as the opposite. So no- goes **only on words that describe** (`nosana`, `nobona`), never on an action, a person, or a feeling that is also an action: ama, konfida, respeta, spera. Even there a risk stays if no stands after esi: `nobona` bad, `no bona` not good. In the strict form the two can’t be confused, and the hands tell them apart too.

**5. ma is two things.** Alone it is “together”, as in the name Auma. In front it is “make it so”. `ma sana` and `masana` sound alike. And in fast speech `a mara`, to the sea, sounds like `amara`.

**6. Three words from January to say with care.** `tano`, place, at the start of a sentence sounds like `ta no`, they don’t. Say `iti tano` or `ita tano`. It is also “five” in Swahili. And `susa` dirty, `suda` already, `suba` about and `suna` nine are one sound apart.

**7. ori- needs somewhere to go back to.** January allowed it only on states with a natural balance: well, calm, whole. Version 21 keeps that.

**8. Bad meanings abroad.** I checked by computer against word lists in about 30 languages and rude-word lists. Those lists are not in this folder, so nobody can rerun it from here. No native speaker was asked.

| Form | Problem | What we did |
| --- | --- | --- |
| `irana`, holding a grudge | It means “of Iran” in several languages. A grudge should not carry a country’s name | `ira` became **ikari** (Japanese for anger): ikarila, ikarira, ikarina |
| `borana`, a boredom that stays | The Borana are a people in Ethiopia and Kenya | `bora` became **bosani** (Indonesian bosan) |
| `prodana`, proud for good | “Sold” in Russian, Croatian and others | `proda` became **fiero** (Italian) |
| `kamina`, from bed + the old -ina | A strong insult in Hindi and Urdu, same sound [read] | Gone. With -sa it can’t be built |
| `ma-avi`, `du ma`, `ta ma` | `mavi` is dung in Swahili. The other two open a common curse in Vietnamese and Chinese [read] | The hyphen and its gap for the first. Say `weto`, not ma, after du and ta |
| `orisana`, get well again | Very close to Òrìṣà-ńlá, a Yoruba god [read]. Sacred, not rude | Kept. Yoruba speakers, tell us |
| `hapila`, pleased | Arabic has no p, and habila can be heard as foolish, in some dialects [read] | Kept. Arabic speakers, tell us |
| `amara`, I love you deeply | “Bitter” in Italian. It is also a girl’s name in many places | Kept. It is the heart |

## What changed its meaning

- **A word no list has can be good Auma.** That overturns rule 16 of version 20.
- **amala, amara, amana** go back to love ya (and I like), I love you deeply, I am devoted to you. In version 20 they said unconditional, romantic and communal love. Those can be said in words.
- **sana** means healthy. In version 20 it said heal, which becomes `masana`. This is a choice and not a return.
- **sanatano** goes back to hospital. In version 20 it said shrine, which stays `templo`.
- **-sa** and **-ari** take over from version 20’s -ao and -isto: `fortasa`, `lerari`.
