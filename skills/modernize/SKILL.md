---
name: modernize
description: Bring an old pull request up to date and decide honestly whether it should still exist. Use when Nicolas asks to rebase a PR, update a stale PR, or "modernize".
---

# Modernize

Modernize the idea, not just the branch. A clean rebase does not prove the PR still belongs.

## Guardrails

- Use a disposable worktree if the active checkout is dirty or in use.
- Modernizing authorizes rebasing and updating the PR branch with `--force-with-lease` against the pre-rebase head SHA only. Never merge, close, retarget, or post a PR comment Nicolas did not ask for.

## Check intent and drift

Fetch the latest base and PR head, record the pre-rebase head SHA, and read the PR's goal, reviews, and full diff. Inspect commits and merged or open PRs on the base branch since divergence for conceptual conflicts:

- Was the problem already solved or replaced?
- Did APIs, types, schemas, or ownership boundaries change?
- Was the touched code deleted, moved, or intentionally simplified?
- Would landing this restore old behavior or create two ways to do the same thing?

## Choose a disposition before pushing

- **MODERNIZE:** Goal and shape still fit. Rebase onto the fetched base, resolve conflicts to preserve intent and newer invariants (reassess if a conflict reveals an architecture clash), inspect `git range-diff` and the final diff, run focused checks, and push with `--force-with-lease`.
- **REWORK:** The goal still holds, but a mechanical rebase keeps the wrong design. Explain the smallest rewrite and stop before pushing unless Nicolas asked for the rework.
- **CLOSE:** Superseded, obsolete, or not worth the cost. Cite concrete evidence and stop. Do not rebase or close without permission.

## Report

Lead with `MODERNIZE`, `REWORK`, or `CLOSE` and the reason. Include the PR link, meaningful base-branch changes or conceptual conflicts, the rebase, push and check results, and the remaining decision or what could not be verified.
