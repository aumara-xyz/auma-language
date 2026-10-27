# EXPERIMENTAL Auma intent/evidence profile 0.1

**Status: proposed specification for review. No operational runtime, security mechanism, permission evaluator or provenance verifier is implemented by this release.** Conversational Auma remains usable without this profile. A schema-valid envelope can still be false, forged, stale, irrelevant or unauthorized.

## Purpose and boundary

Use an explicit structured envelope when a system needs to distinguish an utterance, a proposed action, a claimed evidence basis and an externally issued permission. Auma token spelling never grants authority. The schema is a data-shape contract, not an execution contract. Its `verified` and `granted` values are declarations which require independent trusted verification; self-asserted values confer nothing.

The language canon governs lexical meaning. External application policy and an accountable human or system authority govern operations. No grammar marker, model-generated statement, schema pass or historical language document can replace that external authority. This profile does not define tool execution, access control, identity management, signature verification, audit storage, revocation checks or a protected runtime.

## Envelope fields

See `intent-evidence-profile-v0.1.schema.json`. Unknown fields and enum spellings are rejected structurally.

| Field | Explicit values / meaning |
| --- | --- |
| `profile` | `auma-intent-evidence/0.1-experimental` |
| `canonVersion` | `canon-v17` |
| `intent.kind` | `inform`, `ask`, `propose_action`; the last is a proposal, never an instruction to execute |
| `intent.operation`, `intent.target` | Explicit text identifiers; their interpretation is an external application concern |
| `claim` | Human-readable proposition being discussed, distinct from the evidence records |
| `evidence[].basis` | `observed`, `reported`, `inferred`, `intuitive`, `unknown` |
| `evidence[].outcome` | `supports`, `contradicts`, `inconclusive`, `not_observed`, `searched_no_match`, `not_applicable` |
| `evidence[].sourceRef` / `contentSha256` | Reference and digest claimed for the actual evidence bytes; neither authenticates a source alone |
| `evidence[].verification` | `unverified`, `verified`, `rejected`; only an external trusted verifier can establish verified provenance |
| optional `verifierRef` | Identifies the external verification record, required by a future consuming system before it trusts `verified` |
| optional `observedAt`, `validUntil` | Explicit freshness context; date strings are not authenticated or temporally validated by this schema |
| `permission.decision` | `unknown`, `granted`, `denied`; never inferred from evidence basis/outcome |
| `permission.authorityRef`, `scope` | Authority and exact proposed operation/target bounds to be checked externally |
| optional `grantRef`, `expiresAt` | External grant record and expiry; a future consumer must require/verify these before trusting a grant |

A future implementation would need a separately reviewed trust model: authenticate issuers and verifiers; resolve immutable references and recompute hashes; verify scope, target, expiry and revocation against trusted external grants; preserve conflicting evidence; and reject missing/unknown permission for operations. Those obligations are requirements for future work, not implemented guarantees. The optional fields support non-action conversations with incomplete information; a schema pass cannot make an incomplete proposed action executable.

`not_observed` means no observation is claimed. `searched_no_match` describes the result of a specified search; it does not prove universal absence. A credible search record needs the query, searched scope, time and provider response in the referenced evidence. Inferring no-match from a missing observation is invalid. `intuitive` can be recorded as a human source claim but never upgrades to verified evidence by its label.

## Compatibility with conversational v17 and older Paladin terminology

This table is a semantic boundary summary, not an import of an old document or patent. No private source text is included.

| Form | Current conversational meaning | Legacy-machine reading that must not be assumed | Explicit profile representation |
| --- | --- | --- | --- |
| `di` | of / possession | evidence operator | `evidence[]` with explicit basis, source and verification record |
| `nuna` | I know by seeing; claimed direct observation | freshness or verified observation | `basis=observed` plus externally checked provenance and timestamps |
| `moga` | might / may, possibility | authority / permission grant | `permission.decision` and verified external authority/grant/scope |
| `nevidi` | not witnessed / unseen | search executed and empty result | `outcome=not_observed`; use `searched_no_match` only with an actual scoped search record |
| `pasuna` | deprecated form | active past/was marker | conversational `pasa + verb`; no old-profile import without migration |
| `odi/padi/intu` | hearing / reasoning / intuition source claims | authenticated sources or guaranteed truth | explicit basis enums and independent verification where applicable |
| `no` | conversational negation | access-control deny operator | `permission.decision=denied` is still checked against external authority |

No automatic conversion of old machine utterances is specified. Reconstruct their intent, provenance and permissions from original records rather than guessing from tokens. Root compatibility does not imply machine-protocol compatibility.

## Fixtures and validation scope

`tests/fixtures/intent-evidence.json` is deliberately **unverified** and has permission **unknown**. It demonstrates shape only and is not evidence or a grant. Tests reject enum misuse and unknown fields, while demonstrating that structurally valid declarations still need external review. This release contains no executor, permission middleware or provenance verification implementation.
