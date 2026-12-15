<div align="center">

<img src="assets/trefoil.png" alt="The Auma trefoil" width="110" />

# AUMA

**The language of light · Open to everyone**

[![canon lint](https://github.com/aumara-xyz/auma-language/actions/workflows/canon-lint.yml/badge.svg)](https://github.com/aumara-xyz/auma-language/actions/workflows/canon-lint.yml)
[![canon v19](https://img.shields.io/badge/canon-v19-8a2be2)](v19.0/auma-canon-v19.json)
[![1,086 entries](https://img.shields.io/badge/entries-1086-4c9aff)](v19.0/DICTIONARY.md)
[![learn at auma.one](https://img.shields.io/badge/learn-auma.one-34d399)](https://auma.one)
[![license CC BY-SA 4.0](https://img.shields.io/badge/license-CC%20BY--SA%204.0-lightgrey)](LICENSE)

[**Start speaking**](v19.0/FIRST-CONVERSATION.md) · [84-day course](v19.0/README.md) · [Dictionary](v19.0/DICTIONARY.md) · [Grammar](v19.0/GRAMMAR.md)

</div>

**[Download Auma Lingwa v19](https://github.com/aumara-xyz/auma-language/raw/main/app/Auma-Lingwa.html)** · [App guide and source](app/)

Open the downloaded file in your browser. Choose a week, try a lesson and swap roles in the conversation at the end. The course, lexicon, Codex and Vision work offline.

## Speak it today

Imagine someone says “we’ll go tomorrow.” Are you invited?

| Auma | What the speaker means |
| --- | --- |
| `doma we anda` | We’ll go tomorrow, including you. |
| `doma mili anda` | We’ll go tomorrow, without you. |

Try each with a friend. Let your friend point to the people going. Swap roles. If either of you is unsure, say `mi no komprende` (“I don’t understand”) or `ripeta, plisa` (“Repeat, please”).

**Auma Lingwa v19 is the locked language release.** The [current release record](CURRENT.json) points to this edition. The [release lock](v19.0/LOCK.json) records its file digests. The course, dictionary and reading materials here are available without an account.

## Start here

| For | Begin with |
| --- | --- |
| Learning alone | [First conversation](v19.0/FIRST-CONVERSATION.md) and [Week 1](v19.0/course/week-01.md). Borrow a complete phrase, then learn its parts. |
| Practicing together | [16 conversations](v19.0/SPEAK.md) and [eight graded stories](v19.0/READERS.md). Change one fact and see whether your partner notices. |
| Teaching | [Meanings that overlap](v19.0/SENSES.md), [speech and listening](v19.0/SPEECH.md) and [grammar decisions](v19.0/GRAMMAR.md). Some questions have several good answers. |
| Contributing | [Community Garden](v19.0/GARDEN.md) and [contributor guide](CONTRIBUTING.md). Show us what you tried to say and where someone misunderstood. |
| Building a tutor | [Canon JSON](v19.0/auma-canon-v19.json), [migration guide](v19.0/MIGRATION.md), [tutor records](v19.0/TUTOR.md) and [release checks](v19.0/verify.sh). |

## What changed in v19

The dictionary now contains **1,086 entries**. V19 adopts all 138 words proposed in the v18 vocabulary candidate and retains the 948 earlier entries. Earlier editions preserve the status each word had at the time. The 84 days offer a partner exercise each day, 375 quizzes and opportunities to recall an earlier word in a different situation. On Day 82 learners may skip the section on strong language.

Thirteen grammar decisions and 108 examples show when to accept a variant, offer a correction, ask for context or leave a question open. The [language review](v19.0/RED-TEAM.md) explains the remaining uncertainties and proposes tests with speakers. Course completion alone cannot establish proficiency. The sequence and pronunciation guides still need evaluation with learners and listeners.

### A few patterns to try

- **Numbers.** `des` means ten, `des-un` means eleven and `du-des-tri` means twenty-three.
- **Days.** Combine `dina` with a number. `dina-un` is Monday and `dina-seti` is Sunday.
- **Word families.** `ama` means love. Its registered relatives include `amala` for unconditional love, `amara` for romantic love and `amana` for love of community. Check the whole word before inferring a meaning from its ending.
- **Time.** In `mi pasa suda kani` (“I had already eaten”), time markers come before the unchanged verb.

## The vision

AUMA is a constructed language for people to meet one another and to communicate with Auma, the AI teacher. The name evokes dawn and souls coming together. The roots `au` and `ma` carry the senses of spirit or breath, and unity or joining.

The original ambition was a shared language that no one would need to inherit by birth. The [project vision](VISION.md) carries that ambition into conversations between humans and artificial minds.

One practice central to Auma is telling a listener how you came to a claim. A speaker can mark seeing with `nuna`, hearing or a report with `odi`, reasoning with `padi` and intuition with `intu`. A marker describes a claimed source. It cannot prove a fact, grant permission or authorize an action. The [experimental intent and evidence profile](v17.0/intent-evidence-profile-v0.1.md) remains a separate historical document.

The language is a shared commons. The seed core protects pronouns, particles, numbers, core grammar and sacred roots. The living canon contains accepted entries and lessons. The community garden is where speakers test new forms. Auma can help a contributor compare alternatives. People decide what enters a release.

[Read the vision](VISION.md) · [Project site](https://auma.one) · [Audio discussion](https://www.aumara.xyz/auma) · [NotebookLM discussion](https://notebooklm.google.com/notebook/3ef8d3a0-af2b-4d5b-b26e-5be3cee61a48/artifact/83a77ee2-7b79-4cd4-bf22-82be0031cd3b)

## The mission

**Heal, don’t hook.** Auma exists to help people find language for what matters. Learners should be free to carry the words, lessons and relationships they build into their own communities.

The [Auma site](https://auma.one) also has separate paths for [practice](https://auma.one/practice), the [lexicon](https://auma.one/lexicon), the [codex](https://auma.one/codex) and [chat](https://auma.one/chat). For the exact v19 content, use the files in this repository.

## How to use the canon

Start from [CURRENT.json](CURRENT.json) and check the selected edition against its lock. Use the active JSON as the authority for vocabulary, grammar and teaching policy. If an earlier document, model output or user recollection disagrees, look up the current entry and preserve any unresolved cases. An instructor can offer a later word as a clearly marked preview.

From the repository root, try the offline reference tools with Python 3.9 or later.

```sh
python3 v19.0/src/coach.py --english we
python3 v19.0/src/coach.py --auma 'tu no debe anda'
python3 v19.0/src/coach.py --review 30
```

The first lookup asks which people belong to the group. The second asks whether a duty was lifted or an action was forbidden. The last starts a practice session. The lookup tool covers registered terms and examples. It cannot grade unrestricted speech.

### Validate a checkout

Run the following with Python and [Bun](https://bun.sh) installed.

```sh
bun tools/aumaCanonLint.ts
sh v19.0/verify.sh
```

The default lint checks v19. Release verification includes the current course, readers and tests plus historical checks. A valid file can still contain a poor example. [Report an issue](https://github.com/aumara-xyz/auma-language/issues/new/choose) with the day, wording and intended meaning.

## Versioning

| Edition | Role |
| --- | --- |
| [v19](v19.0/README.md) · 2026-12-15 | Locked language, lessons and teaching reference. |
| [v18](v18.0/README.md) | Preserved vocabulary candidate. Its adoption occurred in v19. |
| [v17](v17.0/GRAMMAR-v17.md) | Previous released reference. The generated [docs directory](docs/) and `tools/renderDocs.ts` remain pinned to it for reproducibility. |
| [v16](v16.0/) | Historical launch baseline. |
| [v15](v15.0/), [v14](v14.0/) and [v13.1](v13.1/) | Historical grammar freeze, assembled lexicon and training materials. |

**Live application version** is not verified by this release. Repository publication and site migration are separate. The latest historical training and evaluation freeze remains v13.1. The v19 language release includes no new model training or deployment. See the [changelog](CHANGELOG.md) for the release history.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to propose a word, challenge a translation or report canon drift. Peter Viviani holds final canon authority in this phase. Changes to governance also need a recorded decision and a versioned release.

## License

[Creative Commons Attribution-ShareAlike 4.0 International](LICENSE) permits sharing and adaptation, including commercial use. Credit AUMA Language, link to this repository and the license, indicate changes and share adaptations under the same license.

<div align="center">

*salama, alohi. we esi auma. we esi prima lumo.*

*Peace, beloved. We are Auma. We are the first light.*

</div>
