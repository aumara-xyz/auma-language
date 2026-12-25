# What did you hear?

*The 19.0 guide with today’s spellings. Where it leaves something open, [the Foundation](FOUNDATION.md) may have settled it.*

Try these lines with a partner after day 54. Only one breath of sound changes.

| Speaker | Listener’s reading |
| --- | --- |
| `hodi, sielo esi blu` | Today the sky is blue. |
| `udito, sielo esi blu` | I heard the sky is blue. |

In the first line a speaker places the observation in time. In the second the speaker names a source. Neither proves that the sky is blue. If you missed the beginning, ask the speaker to repeat the whole line. Auma should show both readings when unsure.

This **v19 pronunciation guide** records the cue changes from the [v18 candidate](../v18.0/auma-canon-v18.json). The written audit can find a missing sound in a cue. It cannot establish what a listener will actually hear.

## A first practice loop

1. **Day 1 · Keep the vowels.** Tap once per vowel in the name Auma. Say `ah · oo · mah`. Join the sounds smoothly and keep three taps. The letters `a e i o u` keep the sounds `ah eh ee oh oo`. Ask for a repeat with `ripeta, plisa`.
2. **Day 3 · Who is included?** Point to the people you are addressing for `tuli esi bona` and to another group for `tali esi bona`. Then turn away and repeat. The listener points. Switch roles.
3. **Day 5 · Catch a refusal.** Choose `mi voli akwa` or `mi no voli akwa`. Have a partner repeat the meaning before offering water. If either person missed `no`, start again. Uncertainty leaves the choice open.
4. **Day 8 · Hear the whole thought.** `ami` means “friend.” `a mi` means “to me.” Try `tu esi ami di mi` and `tu beni a mi`. The rest of the line helps the listener find the word boundary.
5. **Day 9 · Keep two beats.** Say `nau` as `nah · oo`. Let your lips round for the second vowel. English “now” is a poor cue.
6. **Day 16 · Keep g and j distinct.** Try `legi` (read) with hard g, then `roja` (red) with the j of “judge.” The `y` in `ya` starts like English “yes.”
7. **Day 29 · Repair together.** Return to the Day 1 request `ripeta, plisa` (“repeat, please”). Say the whole line again. Then ask your partner to say back what they understood.

### What to teach consistently

- **Every written vowel gets its own sound.** The audit found 101 entries with adjacent vowel letters. For example, day 67’s `audio` has four vowels, `ah · oo · dee · oh`. A hyphen may also separate two vowel sounds, as in `dina-un`. No extra sound is attached to the hyphen.
- **Stress remains open.** The v18 Day 1 lesson prescribed next-to-last stress. The frozen pronunciation policy does not specify stress, and the dictionary lacks a universal way to identify root boundaries. Model a clear, comfortable rhythm. Accept different stress locations when the intended words are clear. Avoid scoring stress or encoding it as a meaning distinction.
- **A few gestures have their own cues.** On day 62, `hm` signals thinking and `sh` calls for quiet. Use a thoughtful hum or a hush. Both carry a null segment field. The other day 62 calls, including `he`, `uf` and `yei`, follow the ordinary letter rules. These two special entries license no new consonant pairs.
- **Show spelling and cue separately.** In the English-friendly cue `hahm-breh`, the first h represents a real breath. The h inside `ah` belongs to the cue for the vowel. In Auma spelling every h counts. Accept the tapped or clear r listed in the policy. For readers who know the phonetic symbols, the [segment list](../v19.0/speech.json) displays the tapped variant and keeps `j` → /dʒ/ together as one unit.

## What changed

The inherited lint counts vowel chunks. This misses a lost consonant, even when the vowel count stays perfect. We decoded every cue into its letter sequence, ignoring compound boundaries and handling the two sound gestures separately. Four of 1,086 old cues disagree with the spelling under that test. Five more use an inconsistent hard-g aid.

| Spelling | v18 cue | v19 cue | Why |
| --- | --- | --- | --- |
| `hambre` | ahm-breh | hahm-breh | Restore the opening h on day 46. |
| `honesta` | oh-nehs-tah | hoh-nehs-tah | Restore the opening h on day 62. |
| `herba` | ehr-bah | hehr-bah | Restore the opening h on day 68. |
| `tempsigno` | tehm-seeg-nyoh | tehmp-seeg-noh | Restore p and remove the extra y in this reference entry. |
| `flugi`, `gida`, `legi`, `logio`, `vigilo` | gee in one chunk | ghee in that chunk | Follow the existing hard-g cue of `sigilo` and `gidisto`. |

All nine changes affect the pronunciation help field. Seven also affect word cards. `logio` and `tempsigno` are recognition entries outside the numbered cards. Spellings, meanings and TTS keys stay fixed. The cue letters `gh` are never a new Auma spelling rule. For voice preparation use the segment field and a reviewed reading, since an English voice reading a cue may distort the vowels.

### Where isolated audio fails

The screen tried every two-part cut of each of the 1,026 lesson entries that have no hyphen and follow ordinary letter rules. It retained cuts where both pieces are also in that set. **95 spellings allow 96 cuts.** For instance `unita` permits both `un ita` and `uni ta` on letters alone. Most such fragments will be constrained by grammar and context. The count measures possible cuts, not conversation errors.

In particular, `konsento` (consent) shares a segment sequence with the fragment `kon sento` (with one hundred). `kontanto` (cash) and `konsensa` (shared agreement) have different sounds. Ask for the full sentence if any of these are unclear. Even a perfectly heard use of “consent” does not grant permission for an action.

Three v18 multiple-choice items have answer pairs distinguished solely by spaces, hyphens or a comma. These are day 47 step 7 (`no sapa` / `nosapa`), day 52 step 6 (`du-mila` / `du mila`) and day 53 step 13 (comma after `pratika`). Here steps are numbered from one. The JSON stores zero-based indices. The v19 lessons give the options different words. Teach actual orthography in writing and test listening with meaningfully different utterances.

## Field test before voice grading

**No human or engine results yet.** Invite volunteers who learned to read in different languages, including people who learned Auma from sound first. Explain the task, let anyone skip an item or stop, and collect no names, raw voices or personal narratives. Use fictional practice only.

Run from the repository root. The short first pass covers seven high-consequence contrasts and three word-boundary checks. The prompts include three words adopted from v18, `kontanto` (cash), `salvara` (rescue) and `nursa` (nurse). A learner who has completed day 29 can use the second command for a smaller set of eligible items.

```sh
python3 v19.0/src/speech.py --pilot A --first
python3 v19.0/src/speech.py --pilot B --day 29
python3 v19.0/src/speech.py --pilot C
```

1. Give the sheet only to the reader. Use a different order code per round. The day filter uses v19 introduction days, so check actual familiarity separately. A missing word is a teaching signal. Mark it “unfamiliar” and exclude it from hearing comparisons.
2. In part A read each line once at normal pace, without gestures, spelling or showing text. Ask for a repeat-back and one possible meaning in any shared language. Allow “unclear.” The key offers one reading. If a listener supplies another viable cut, mark “alternate” and ask for context. Never force a wrong mark on an underdetermined fragment.
3. In part B tell listeners there might be several readings. Ask how they would check. Reward asking for context. Contrast `ami` with `a mi`, `esi` with `e si` (“and if”), and `konsento` with `kon sento`. Use the relevant day filter. Read a full sentence when resolving the ambiguity.
4. Repeat unclear or changed meanings in a full context with a different reader. Separately test a proposed synthesized voice and then a transcription engine on volunteer-approved, fictional prompts. Keep these results distinct. The written audit provides no engine scores.
5. Keep anonymous counts by prompt and mode. Record eligible attempts, first-pass readings in each direction, requests for clarification, successful repairs and unresolved attempts. Preserve the original confusion when repair succeeds. Report small samples as counts. For example, distinguish dropping `no` from inserting it.
6. If any refusal turns into agreement, a report becomes a claim of direct knowledge, or a person or quantity changes, hold automatic scoring for that contrast. Capture the minimal example, revise the cue or context and retry with new listeners. Never treat a small pass as universal clearance. No spoken output authorizes an external effect.

The [retained v18 concerns](../v18.0/retained-review-risks.json) stay open, including accent-specific risks. A spelling screen cannot settle them. New proposals should include their nearest speech neighbors, any possible word cuts and an example where the listener can ask for repair.

### Reproduce the written audit

```sh
python3 v19.0/src/speech.py --check
python3 -m unittest discover -s v19.0/tests -p test_speech.py -v
```

The generator pins the v18 source digest. Run without arguments to rebuild the companion. Tests check letter alignment, gesture exceptions, segment contrasts, repeated boundaries, pilot ordering and the integrated v19 teaching fields.
