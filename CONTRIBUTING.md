# Contributing to AUMA Language

**Start with [the Foundation](v20.0/FOUNDATION.md) and the [dictionary](v20.0/DICTIONARY.md).** Show us the sentence you wanted to say, what another person understood and what you tried next. A small misunderstanding between speakers can tell us more than a long list of synonyms.

The active definition lives in the [20.0 canon JSON](v20.0/auma-canon-v20.0.json), identified by [CURRENT.json](CURRENT.json). Check it before relying on an older lesson, a model response or a remembered expression. The [v18 proposal records](v18.0/README.md) remain historical. Their 138 proposed entries were adopted in v19.

## Choose the right path

| What happened | Where to start |
| --- | --- |
| The lesson, teacher or dictionary display disagrees with the active canon. | [Report canon drift](https://github.com/aumara-xyz/auma-language/issues/new?template=canon-drift.yml) under `bug: canon drift`. Include the incorrect form, correct entry, version and location. |
| You need a phrase, a new meaning or a new word. | Start in the [Community Garden](v19.0/GARDEN.md). Use the [new word form](https://github.com/aumara-xyz/auma-language/issues/new?template=propose-new-word.yml) for a new root. |
| An existing form causes repeated misunderstandings or harm. | [Propose a deprecation](https://github.com/aumara-xyz/auma-language/issues/new?template=propose-deprecation.yml) under `proposal: deprecation`. Accepted spellings no longer change. Name the form, the harm and a second word that could stand beside it. |
| You want to change who decides or how a decision is appealed. | Open a [governance discussion](https://github.com/aumara-xyz/auma-language/issues) using the `governance` label. Describe the current rule, proposed change and affected people. |

Use short, fictional examples when reporting a problem. Keep private messages, recordings, identities and personal details out of public issues.

## Try an existing expression first

Suppose a learner wants to say “headache.” Test `dolo en kabesa` with a partner. If that works across the situations you care about, a phrase may be enough. If it repeatedly fails, explain exactly what meaning was lost. That gives the next proposal a test.

For a new word, first run `python3 v20.0/src/new_word.py yourword`. It compares the word with the whole dictionary, as heard by speakers of eight languages. Then open one issue per proposed form and include the following.

- Lowercase spelling, intended meaning, part of speech, pronunciation and the source of the idea.
- A natural example with an English gloss, plus the closest existing expression and why it falls short.
- Nearby sounds or spellings, possible collisions with protected roots and relevant cultural concerns.
- A proposed teaching point, the words learners need first and the effect on existing material.

The [proposal template](v19.0/garden/template.json) and [examples](v19.0/garden/examples/) distinguish a phrase, a new sense and a proposed root. Run the offline checks from the repository root.

```sh
python3 v19.0/src/garden.py
python3 v19.0/src/garden.py path/to/your-draft.json
```

The first command checks the examples. The second checks your own draft. Keep earlier revisions and disagreements visible. Use only consented, anonymous aggregates for public feedback. If nobody has tried the expression yet, say so. A clean check establishes no consensus.

## How a proposal becomes canon

Auma can help draft alternatives and explain existing entries. Speakers can test and challenge them. Peter Viviani holds final canon authority in this phase. A proposal remains in the Garden until a recorded decision and versioned release admit it. Protect sacred and seed meanings, distinguish original words from added senses and preserve dissent. A decision about an edition does not establish separate owner review of each example.

Hard profanity can express frustration or intensity. Identity slurs, dehumanizing attacks and language designed to demean a group have no place in the canon. For a sensitive concern, describe the issue without targeting an individual.

## For maintainers

Keep locked releases immutable. Prepare amendments in a new edition. For a changed or retired form, review pronunciation cues, speech keys, exercises, readers, retrieval data and any affected model evaluations. Carry corrections forward with regression tests and a migration note. Keep learner progress tied to its source version. Publish a new release record and lock only after review and authorization.

Run the checks from the repository root using Python 3.9 or later and Bun.

```sh
bun tools/aumaCanonLint.ts
sh v20.0/verify.sh
```

The default lint targets 20.0. Every release must have zero lint errors. Review warnings and retain evidence of unresolved issues. The verifier also exercises historical checks. Passing tests cannot establish semantic completeness, community adoption, cultural acceptance or listening performance.

The old `docs/` pages, `tools/renderDocs.ts` and `tools/releaseCheck.py` belong to the v17 reproducibility checks. Generate 20.0 material with its own [versioned tools](v20.0/src/). Never edit v19.0. Teaching app updates, deployment and model training each have a separate lifecycle.
