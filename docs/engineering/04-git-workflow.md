# Git Workflow & Collaboration Guidelines

> *Living document — continuously updated. Last updated: 2026-07*
>
> Org-wide standard, restated with Sentinia specifics. Applies to every
> contributor regardless of technology stack.

---

## Objective

Stable codebase · high code quality · easy collaboration · clear ownership ·
traceable history · predictable releases · minimal merge conflicts.

## Core principles

- The `main` branch always remains **stable**.
- Every change is **reviewable**.
- Every feature has a **dedicated branch**.
- Every contribution is **linked to an Issue** whenever possible.
- Every Pull Request explains **what changed**, **why it changed**, and **how it
  can be tested**.

---

## Branch strategy

Feature-branch workflow.

```
main
│
├── feat/...
├── fix/...
├── refactor/...
├── docs/...
├── test/...
└── chore/...
```

`main` represents the latest stable version. **No development occurs directly on
main.**

### Main branch rules — protected

Not allowed: direct commits · direct pushes · force pushes · rewriting history.
All modifications go through a Pull Request.

Protected branches: `main`, `prod` (future).
Rules: no direct pushes · no force pushes · PRs required · approval required ·
branch deletion disabled.

### Branch naming

Concise, descriptive, lowercase.

*Sentinia examples:*

```
feat/proxy-openai-compat        feat/mcq-logprob-prober
feat/tri-detector-router        feat/bits-ledger
feat/decoy-vault                feat/streaming-rehydration
fix/rehydration-chunk-boundary  fix/router-timeout-fail-open
refactor/probe-batching         docs/threat-model
test/ledger-bits-math           chore/import-linter-ci
```

---

## Development workflow

```
Create Issue → Create Branch → Develop Feature → Commit Changes
→ Push Branch → Open Pull Request → Code Review → Approval → Merge into main
```

Follow this for **every** feature regardless of size.

### Working on an Issue

1. Select or create a GitHub Issue.
2. Assign it to yourself.
3. Create a branch from the latest `main`.
4. Begin implementation.

Every feature corresponds to a single Issue whenever practical.

---

## Commits

Commits should be meaningful. **The source of truth is the PR description.**

---

## Pull Request requirements

Every PR must answer three questions.

**What was changed?** — describe the implementation.

> - Added MCQ logprob prober behind `BaseProber`
> - Added distractor loading from `configs/probe_calib/`
> - Wired probe results into `AuditVerdict`

**Why was it changed?** — the motivation.

> - Implements Issue #24
> - Core of the verification-asymmetry audit (ADR-0004)

**How can it be tested?** — the reviewer must know exactly how to verify.

> 1. Start `llama-server` via `docker/compose.yml`
> 2. Run `pytest tests/implementations/test_mcq_probe.py`
> 3. Run `python scripts/calibrate_probes.py --attribute location`
> 4. Confirm no-signal texts give p(true) ≈ uniform
> 5. Confirm explicit-statement texts give p(true) > 0.9

**Screenshots** — optional; useful for dashboard PRs.

**Breaking changes** — clearly flagged (env vars changed, DB schema updated, API
endpoints modified, **`engine/models/` touched**).

### PR checklist

- [ ] Code builds successfully
- [ ] Tests pass
- [ ] Documentation updated (if needed) ← **docs live in the same PR**
- [ ] No debug code remains
- [ ] No unused files
- [ ] No unnecessary dependencies
- [ ] Branch is up to date with `main`
- [ ] **Safety invariant checklist reviewed** (see [`03-safety-invariants.md`](03-safety-invariants.md))

---

## Code review policy

Every PR must be reviewed before merging. Reviewers evaluate: code quality,
readability, correctness, maintainability, naming consistency, documentation,
testing.

Reviews are **collaborative discussions** intended to improve the codebase.

## Approval policy

No PR may be merged without approval. The designated **Product Manager (PM)** is
responsible for final approval, ensuring:

- The implementation satisfies the Issue requirements.
- The code aligns with the project's architecture and engineering standards.
- The feature is complete and production-ready.
- Any requested changes from reviewers have been addressed.

## Merge policy

- **Squash and Merge** by default — keeps history clean.
- Delete the feature branch after merging.
- Ensure the associated Issue is linked and closed.
- Avoid merge commits unless they provide clear value.

---

## Issue management

Every significant task has a GitHub Issue containing: Objective · Description ·
Expected Deliverables · Acceptance Criteria · Assignee · Labels · Milestone.

Issues are **the source of truth for planned work.**

## Branch ownership

A branch belongs to the contributor assigned to the corresponding Issue. Others
should avoid committing directly to it unless explicitly requested. Collaborate
through Pull Requests rather than direct edits.

## Synchronizing with main

Sync your branch with the latest `main` regularly, and **always before opening a
PR**.

## Conflict resolution

- Resolve conflicts **within the feature branch**.
- Test the application again.
- Ensure no functionality is broken before requesting review.
- **Conflicts are never resolved directly on main.**

---

## General collaboration guidelines

- Keep PRs focused on a single feature or fix.
- Avoid mixing unrelated changes.
- Communicate major architectural changes **before** implementation (→ ADR).
- Respect ownership of assigned Issues.
- Keep discussions professional and solution-oriented.
- Prioritize readability over cleverness.
- Leave the codebase in a better state than you found it.

---

## Sentinia additions

- **Docs ship with code.** A behaviour change without a doc update is an
  incomplete PR.
- **Structural decisions need an ADR** in `docs/architecture/adr/` *before*
  implementation.
- **Touching `engine/models/`** → flag as breaking, tag the whole team.
- **Touching a safety invariant** → requires an ADR and explicit approval; never
  a drive-by change.

---

## Related pages

- [Safety invariants](03-safety-invariants.md)
- [Frozen contracts](02-frozen-contracts.md)
- [ADRs](../architecture/adr/)
