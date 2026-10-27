# AUMA Grammar — the v17 reference

> **Generated from `v17.0/auma-canon-v17.json` (canon-v17, 2026-10-27) by `tools/renderDocs.ts` — do not hand-edit.**
> The canon JSON is the source of truth; if this file and the canon disagree, the canon wins.

Reference version: `AUMA_GRAMMAR_REFERENCE_v17`. v17 is a versioned release. The historical v15 freeze is retained in the JSON; v17 adds evidence-bounded clarifications and explicit open issues. These checks do not prove every sentence or translation correct.

## The sentence

Basic declarative order is subject + predicate + object/complement. Verbs do not conjugate. Fronted wh-questions and optional temporal frames are documented separately; SVO is not an instruction to duplicate an extracted argument.

> `mi esi bona` — I am good · `tu esi bona` — you are good · `ta esi bona` — they are good

**Negation:** `no` directly before the verb — `mi no komprende` (I do not understand).

**Possession:** chain with `di` — `tomo di ami di mi` (my friend's house, literally *house of friend of me*).

## Tense and aspect

Small markers stand before the unchanging verb:

| Marker | Meaning |
| --- | --- |
| `pasa` | past |
| `∅` | present (unmarked) |
| `fura` | future |
| `te` | just happened |
| `ven` | about to |
| `abi` | progressive/habitual (have been / keep) |
| `suda` | perfect (already) |

**Attested stacking order:** [past|future] + [perfect|progressive] + verb  (e.g. "pasa suda kani" = had already eaten)

No particle leaves time contextual: present is a usual default, but yesta/doma or other context can locate the event in the past/future. Unmarked does not mean obligatorily present.

## Questions

Front a wh-word. A subject question uses the wh-word in the subject slot; a non-subject question fronts it and leaves the rest of the clause in its ordinary order, with the questioned argument omitted. ka marks yes/no questions only. Do not add ka to a wh-question. Preserve attested copular forms such as sapa esi tu? (who are you?); a general copular focus/inversion rule remains open.

> ketu esi merkato? (where is the market?)

## The passive

Verb-root + `-iva` with `esi`; the agent is marked by `par`:

> libro esi dona-iva a mi par ami di mi

## Comparison

Pattern: **plu/maks/min + quality + ke + standard**

> plu forta ke penso (stronger than thought)

## Duration

`durante` marks a span (vs. `en = in/after`):

> mi abi lero auma durante tri semana

## Derivation families

| Suffix | Makes |
| --- | --- |
| `-ao` | abstract quality ONLY (fortao, klarao, verao) |
| `-tano` | place (lero -> lerotano = school) |
| `-isto` | agent (lero -> leristo = learner; ensena -> ensenisto = teacher) |
| `-imo` | ordinal numbers (`un-imo` = first, `du-imo` = second) |
| `-iva` | the passive (see above) |
| `-li` | plural / collective (pronouns: `mi → mili`, `iti → itili`) |

## Transparent patterns

- **Numbers:** digit words + `des` build the attested early patterns — `des-un` = 11, `du-des` = 20, `du-des-tri` = 23, `sento` = 100, `mila` = 1000, `milona` = 1,000,000.
- **Days:** dina + number; introduced Day 6 — `dina-un` = Monday … `dina-seti` = Sunday.
- **Root families:** `ama` (love) → `amala` (unconditional), `amara` (romantic), `amana` (communal).

## Pronunciation

The pronunciation policy assigns stable letter sounds. Adjacent vowels are pronounced separately unless a future canon release explicitly marks a diphthong. Example: nau = nah-oo; auma = ah-oo-mah.

**Vowels**

| Letter | Sound |
| --- | --- |
| `a` | ah /a/ |
| `e` | eh /e/ |
| `i` | ee /i/ |
| `o` | oh /o/ |
| `u` | oo /u/ |

**Consonants**

| Letter | Sound |
| --- | --- |
| `b` | /b/ |
| `d` | /d/ |
| `f` | /f/ |
| `g` | hard /g/ |
| `h` | /h/ |
| `j` | /dʒ/ as in judge |
| `k` | /k/ |
| `l` | /l/ |
| `m` | /m/ |
| `n` | /n/ |
| `p` | /p/ |
| `r` | tapped /ɾ/ or clear /r/ |
| `s` | /s/ |
| `t` | /t/ |
| `v` | /v/ |
| `w` | /w/ |
| `y` | /j/ as in yes |
| `z` | /z/ |

Not used: `c`, `q`, `x`.

Interjections such as hm and sh are paralinguistic sound tokens, not normal morphology. They are special-cased in TTS and should not be used to justify digraphs in root formation.

## Predicate patterns and scope

- **subject + no + verb + object/complement** — plain negation, also attested before a modal (mi no pude kompra tempo). Evidence: v16 docs/GRAMMAR.md; reader r3 line 10.
- **subject + (pasa|fura) + (suda|abi) + verb** — attested frozen tense/aspect stack; each group optional. Evidence: grammarFreeze_v15.tenseAspect.stackingOrder.
- **subject + modal + verb + object** — simple modal clause; possibility is not permission. Evidence: lessons/30/14.
- **subject + te/ven + verb** — recent/about-to pattern. Evidence: lessons/58.

The canon registers solo = only / just. A general focus rule for its placement and interaction with other markers remains unresolved. No new focus convention is adopted in v17.

A temporal prepositional frame can precede or follow a clause: pos pluva, arkoiris beni / arkoiris beni pos pluva. Do not mark an equivalent placement wrong solely for position.

## Evidentiality — claimed source

Pattern: source marker, clause. These report a speaker claim, not verified provenance, freshness, truth or permission. Predicate uses of source roots and mixed evidential/tense stacks have no complete rule in this release.

- **nuna**: claimed direct seeing
- **odi**: claimed hearing/report
- **padi**: claimed reasoning
- **intu**: claimed intuition

## Registered derivation and final vowels

Registered outputs are authoritative; analogy is not unlimited permission to coin canon vocabulary.

- **-iva**: append with hyphen, preserving the verb root: kani-iva, skrivi-iva; pronunciation ee-vah
- **-li**: append li in registered forms: mi → mili, tu → tuli, sina → sinali; explicitly plural/collective
- **-tano**: registered place pattern retains the shown root: lero → lerotano
- **-isto**: registered agent forms: lero → leristo, ensena → ensenisto; final vowel is not retained in these examples
- **-ao**: abstract-quality outputs: forta → fortao, klara → klarao; do not mechanically generate fortaao
- **-imo**: ordinal numbers are hyphenated: un-imo, du-imo, des-imo
- **ama family**: amala/amara/amana are named lexical family members, not general-purpose productive suffix rules

A universal final-vowel/stem algorithm and unrestricted suffix stacking require a separate canon decision.

## Number and plurality reference

nula = 0 · un = 1 · du = 2 · tri = 3 · fo = 4 · han = 5 · sisa = 6 · seti = 7 · soka = 8 · suna = 9.

des = 10 · des-un = 11 · du-des = 20 · du-des-tri = 23 · sento = 100 · mila = 1000 · milona = 1000000.

un is the early one form; uno is separately registered as standalone one. Neither is renamed.

bilona and trilona retain the lexicon glosses billion/trillion; a formal long/short-scale convention, recursive hundreds/large-number syntax and decimal pronunciation are open. Do not silently import a scale convention.

Attested quantified bare nouns such as ambi ami remain valid (lessons/58). Bare nouns also occur with plural/generic English glosses in the readers (arbo → trees). -li explicitly marks plural/collective forms. Obligatory marking, numeral agreement and distributive/collective distinctions are not fully specified.

## Open issues — no implied new rule

- **G17-01: Total predicate-slot order** — Combinations of no, tense/aspect, modal, solo and evidentials; scope under multiple markers. Teach attested simple patterns, not an invented universal order.
- **G17-02: Copular and embedded questions** — General focus/inversion rule beyond attested sapa esi tu; embedded wh syntax.
- **G17-03: Productive derivation** — Universal final-vowel handling, suffix stacking, and acceptance of unlisted forms.
- **G17-04: Number and plurality** — Large-number scale/recursion, decimals and obligatory plural marking.
- **G17-05: Seed-core proximity** — soka/sona, suna/luna, tuli/tali and akwa/wata sense boundaries; no roots changed.
