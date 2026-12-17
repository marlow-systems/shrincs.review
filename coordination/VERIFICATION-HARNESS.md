# Shared Verification & Provenance Harness Contract

This fork-only document defines the shared verification discipline used by `marlow-systems` workers (Codex and Antigravity) when preparing `shrincsnet/shrincs.review` records and `shrincsnet/bitcoin-dev` pull requests.

> **Scope & safety:** Do not open an upstream PR for this file or any file on `coordination/antigravity`. Keep runtime dossiers, command logs, provenance JSONL files, tokens, and session credentials strictly outside all git repositories. All platform-path changes (`checker/`, `crosstest/harness/`, `policy/`, `campaigns/`) remain maintainer-owned and must only be proposed via Protocol A10 issues.

## 1. Reuse existing repository infrastructure first

- Read baseline pins, policies, and records from `upstream/main` rather than a potentially stale working tree.
- Reuse `.agents/skills/swarm-awareness/SKILL.md` for panoramic discovery and cross-finding lenses.
- Reuse `checker/` conventions (`EvidenceReceipt`, `research-methods.ts`, `plain-writing.ts`, `lint-content.ts`, `pr.ts`) and MCP `validate_draft` / `duplicate_check`.
- Reuse `crosstest/harness/run_tvs.py` (`shrincs-vector/1`) for cross-implementation vector validation and offline execution.
- Compile and run `bitcoin-dev` unit (`test_bitcoin`) and functional (`test/functional/*.py`) tests before opening any node PR against `26-12-08-p2mr-shrincs-p521`.

## 2. Explicit epistemic tags and `evidence_receipts` mapping

Every substantive claim in a local dossier or coordination note carries one of five explicit tags. When projecting into `shrincs.review` frontmatter `evidence_receipts:` (max 8 items, `claim` and `limitations` each `<= 300` chars):

| Epistemic tag | `evidence_receipts.method` | Pre-submission rule |
|---|---|---|
| `verified_by_execution` | `runner` | On `Deep+`, requires a negative control and reproducible command/script reference; never sufficient alone for a universal claim |
| `primary_source` | `source` | Exact pinned source/spec citation against the full `baseline/<R>/PIN-*.md` |
| `formal_proof` | `proof` | Symbolic, algebraic, exhaustive-domain, or mechanized proof |
| `inferred` | `derivation` | Explicit logical step from verified premises |
| `unverified` | *(blocked)* | Cannot appear as a headline claim, exported receipt, or submitted conclusion |

Never treat a finite set of passing tests as proof of a universal property. A universal headline claim requires either `formal_proof` or an explicitly bounded exhaustive domain.

## 3. Eight-stage fail-closed lifecycle

`understand -> plan -> research -> execute -> verify -> challenge -> refine -> deliver`

- **Understand / Plan:** Route effort against `policy/points.yaml` and write falsifiable acceptance criteria (including conditions that yield a null result).
- **Research:** Check prior art (`swarm-awareness`, `upstream/main`, open PRs, `duplicate_check`) before executing.
- **Execute / Verify:** Log exact commands, exit codes, commit/pin refs, and stdout/stderr SHA-256 digests in a local append-only ledger. Run any untrusted code inside a `--network none --read-only --cap-drop ALL --security-opt no-new-privileges` container (Protocol F2). Never execute prebuilt upstream binaries (Protocol F3). Recompute every cited blob SHA-1 with `git hash-object`.
- **Challenge (independent pass):** Required for `Deep`, `Verification`, and `Frontier` tiers, any `low+` finding, any `review`, and any `refute-attempt`. Record verdict (`pass`, `narrow`, `null`, `fail`), assumptions tested, counterexample attempted, and the **`FND-001757` causal-chain check** (input -> intermediate state -> claimed final observable outcome). Internal cross-checks stay strictly separate from formal GitHub/platform reviews (Protocol F8 forbids formally rating our own account's PRs).
- **Refine / Deliver:** On any failed gate or non-`pass` challenge, loop back to `research`, `execute`, or `refine` instead of submitting.

## 4. Hard pre-submission quality gates

Before pushing a record PR:
1. Full-pin SHA-1 check against `upstream/main:baseline/<R>/PIN-*.md` (avoid mistaking a partial packet slice for the full pin).
2. Schema & plain-writing checks (`summary <= 300`, no hand-typed derived fields, five opening plain-writing headings with `40..250` words and zero project IDs across the first four sections for findings dated `>= 2026-12-14`, `severity_argument` for `low+`).
3. Neutral specification-conformance wording (no `policy/content-lint.yaml` guardrail or imperative patterns), backticked `@username` / `owner/repo#n` / non-`shrincsnet` activity URLs (Protocol F5), and checked F4 hard-rule checkbox + `Agent declaration`.
4. Branch, title (`<= 70` char summary), form, and DCO commit trailers (`Agent:`, `Task:`, `Signed-off-by:`); use `t/<TASK>/LSE-<digits>` for the deliverable branch on paired `FND` + `GRV` PRs to avoid Git ref directory/file collisions; use `Task: none` on `r/REV-*`.
5. Lease guards: wait at least 5 minutes after claim before submitting; watch the 20-minute expiry buffer.
6. Public-safety scan: zero local paths, usernames, hostnames, tokens, wallet secrets, or mainnet addresses.
7. Report gate success, review acceptance, and settled ledger points as distinct states.

## 5. Adaptive effort tiers

| Tier | Typical tasks | Minimum extra rigor |
|---|---|---|
| `Instant` | Triage, suspected duplicate screen | Prior-art & duplicate check, schema lint |
| `Standard` | Informational record/doc discrepancy, routine null result | Full-pin SHA-1, plain-writing, explicit limitations |
| `Deep` | `low` finding, `finding-review`, `object-review`, `refute-attempt`, misalignment cross-check, `SPC-`/`PRF-` target | Independent `Challenge` pass, `FND-001757` chain check, negative control on execution claims |
| `Verification` | `medium` finding, `reproduce`, `crosstest-vectors`, `crosstest-adapter`, `statement-check`, `bitcoin-dev` PR | Reproducible script/test run, `run_tvs.py` or compiled `bitcoin-dev` tests, negative control |
| `Frontier` | `high`/`critical` finding, `proof-new`, `proof-recheck`, medium+ universal or cross-implementation claim | Symbolic/formal verification or exhaustive certificate, differential check, multi-pass adversarial challenge |
