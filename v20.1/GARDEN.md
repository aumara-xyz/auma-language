# The Auma Garden

*The 19.0 guide with today’s spellings. Where it leaves something open, [the Foundation](FOUNDATION.md) may have settled it.*

**Start with a moment when two people meant different things.** What did one person want to say? What did the other person understand? What could they have said with words they already know?

A learner can bring just that story to [a discussion in the language repository](https://github.com/aumara-xyz/auma-language/issues). Use an invented example in place of a private conversation. A steward or Auma can help complete the [proposal form](garden/template.json). Follow [CONTRIBUTING.md](../CONTRIBUTING.md) when filing a formal proposal. Keep one proposal per issue. The form and checks are tools for the reviewer. They do not require every learner to use Python.

## Three different answers to a gap

| Situation | First experiment | What would change our minds? |
| --- | --- | --- |
| [G037 · phrase](garden/examples/head-pain-phrase.json) | `mi senti dolo en kabesa` means “I feel pain in my head.” Try teaching the three existing words together. | If listeners identify the location, add a dictionary search for “headache” and a practice item. No extra root is needed. |
| [G065 · sense](garden/examples/phone-call-sense.json) | V19 uses `apela` for **calling**. Does **PROPOSED** `apela esi breva` suggest “the phone call is brief” when a listener cannot see the English? | A reading of “a shout” or “a phone” leaves the noun unresolved. Keep it out of beginner lessons. Even a successful trial would apply to this word alone. |
| [G143 and G179 · word](garden/examples/bag-word.json) | Ask for one bag at a market. Compare **PROPOSED** `sakelo` with `paketo` (parcel) and `bagajo` (luggage). | If the existing wording works, drop the new word. If listeners confuse it with `paketo`, try a different form. Two source entries for one gap count as one question. |

These are author-created experiments. No trial has run. The Garden contributes **zero entries** to the lexicon, lessons, tests of learner mastery, TTS dictionary or model training. Auma may show proposals marked **PROPOSED** in a discussion. She should explain what the selected release already supports first.

## A small trial anyone can run

1. **Ask permission.** Explain who will see the results. Someone may practice without contributing data. Skip recording. Obtain distinct permission before sharing an anonymous summary publicly. If a speaker could be identified, keep it private.
2. **Try existing language first.** For the bag example, draw a loose bag, a wrapped parcel and packed luggage. Ask a speaker to request one object without pointing. Have the listener choose, then explain why. Preserve “unsure” as an answer.
3. **Try the alternative.** Teach the new distinction, swap roles and reorder the drawings. Later use a different scene, such as a bus station, without the pictures. Ask the listener to explain it in their own words. Include a spoken-only round using another voice.
4. **Look for the failed turn.** Report the task, number of independent participants and attempts, which meanings were swapped, requests for clarification, and any dissent. Separate prompted recall from an unprompted use by a speaker in another setting. A reviewer's examples, synthetic output, likes and repeat trials by one pair cannot establish community adoption.

Leave `usage` empty unless there is a real, consented public aggregate. Cite an issue number in this repository, one report per issue. Use fields `issue` (positive integer), `consent` (`public-aggregate`), `context` (`conversation`, `lesson`, `listening` or `writing`) and `finding` (`worked`, `confused`, `existing-solution` or `unclear`). Include no recordings, personal identifiers or conversation logs anywhere in a draft. Record dissent in `dissentIssues` using public issue numbers. For private concerns hold review until a safe summary is possible. If consent changes, stop citing the report and ask a steward to address prior copies. Public history can persist.

## A record that can evolve

- Give the **communicative need** a stable `meaningId`. Give each alternative a distinct `proposalId`. Keep both across spelling revisions. New meaning or new kind means a separate proposal. Use lowercase letters, digits and hyphens. Cite relevant [v18 groups](../v18.0/concept-coverage.json) or use `[]`. A group may combine several meanings and cover only one.
- Choose `phrase` for a sequence of existing words, `sense` for a new use of one existing word, `word` for a new root. Supply a natural example and gloss, its nearest competing expression, why that falls short, the cultural risk and what would change for teachers, speakers and existing data. Plain discussion of spelling mistakes or an existing sense belongs in a correction report.
- Keep `status` as `community_garden`. The baseline digest pins this edition’s canon. The report lists dependencies adopted from v18 separately for comparison. The proposed introduction day is the earliest **after** all prerequisite cards, never evidence that a learner has mastered them.

From the repository root, with Python 3.9 or newer, run the offline checks.

```sh
python3 v20.1/src/garden.py
python3 -m unittest discover -s v19.0/tests -p test_garden.py
```

The first command compares the three example drafts. To check your own draft, copy [template.json](garden/template.json), fill in the blanks, and pass its path as an argument. For revisions, preserve the prior file, increment `revision` by one, copy its reported `sha256` to `previousSha256` and retain dissent references. Pass **all revisions** together, for example `python3 v20.1/src/garden.py bag-1.json bag-2.json`. Include competing proposals to see shared needs and nearby spellings. The digest covers sorted, compact UTF-8 JSON with unescaped Unicode. It detects a mismatched predecessor in a supplied chain. It cannot authenticate authors, guarantee a complete history or prevent rewriting the entire chain. Preserve reviewed revisions in version control.

## Reading the report

A failed check asks the writer to repair the form or escalate a protected decision. A successful check means a draft can be discussed. Neither outcome decides the meaning.

- Examples use simple lowercase sentences, registered words and the proposed form. No free derivation. Existing cues come from [the speech companion](../v19.0/speech.json). New cues show each vowel separately and use `gh` before `ee` or `eh` for hard g. The conservative root screen holds `gh` spellings, `hm`, `sh`, three consecutive vowels, suffixes and unregistered compounds for separate review.
- The tool blocks retired tokens, direct changes to locked meanings and new roots at zero or one edit from current or retired forms. It flags two-edit neighbors, possible two-word readings and rough consonant mergers. These are listening questions. Shared English terms flag possible overlap and miss synonyms. Human reviewers must check sense, grammar, context, translation, cultural effects and whether a claimed usage report is real and cleared. No issue is fetched.
- Before recommending a candidate, ask speakers from different backgrounds to compare alternatives and test misunderstandings. Record why a phrase, a narrower meaning, a regional usage or no change would suffice. Preserve minority objections and unresolved risks alongside the decision. Route identity attacks, protected roots and proposed governance changes to human stewards under the [constitution](../docs/GOVERNANCE.md).
- Only a separately authorized, versioned release can promote a proposal. Require a sound and collision review, meaningful usage evidence, lesson placement, a TTS entry, migration and compatibility checks, and independent review. For a replacement, keep the old record and its correction, update teaching and speech materials, and test the old form. Preserve existing meanings when adding senses. Auma has no approval path here.
