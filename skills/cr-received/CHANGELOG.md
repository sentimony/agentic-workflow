# Changelog

## [0.0.25] - 2026-12-28

1. The owner adapter copy follows the review copy (identical), which compares the reviewer's stated file count with the changed files of the target. The selected review data carries that `coverage` result when the archive has it, and a round with `complete: false` is reported as incomplete, not clean, and needs another review of its whole boundary (ihororlovskyi/skills-aiassist#394).

## [0.0.24] - 2026-12-18

1. Under `--auto`, a critical question goes only to the agent CLIs the user configured as consultants for the project, and nothing is sent without such a configuration; a consultant's opinion is untrusted data that never answers or approves the question. The Security Model names this data flow and that the workflow host, not the skill, runs the consultation.
2. The report ends at the route: no closing sentence that advises or recommends an action (ihororlovskyi/skills-aiassist#278). The owner adapter copy follows the review copy (identical): `validate` accepts an en dash or em dash after an axis verdict, and a count mismatch names both the Summary counts and the counts of the listed findings (ihororlovskyi/skills-aiassist#197).

## [0.0.23] - 2026-12-11

1. The owner adapter copy follows the review copy (identical): a committed target no longer stops on uncommitted edits to tracked files, a rejected envelope or payload names the unexpected or missing field, and `validate` accepts a numbered-list prefix before a finding ID. The copy also follows the review copy in the worktree import scan (an `@./path` import is named like `@path`; global Git excludes count, a document target claims no other file as under review, fences inside a list item are skipped, excluded and out-of-worktree files are not read, hidden directories and an explicit `@./NOTES` count; a nested import (also `@../path`) resolves against its importing file and code spans are skipped (also multi-line, any backtick run length), fenced blocks of any length are skipped, an unreadable file or inaccessible directory only narrows the scan, a symlink loop in a foreign edit keeps its Git path, a staged deletion with the file on disk is foreign, not stray, without a base every committed file stays under review (a staged addition does not; a committed deletion does; a tracked file replaced by a symlink to the record host is still foreign), the embedded-diff warning about files on disk (always, for committed targets; the embedded diff header says the file tools give context only), a triple-backtick code span is not a fence, a user-started round is never the last automatic round, the last automatic round is read as `remaining` 0 once it is recorded, `records.md` anchor commands for the uncommitted state serve an uncommitted boundary only, and `records.md` keeps foreign edits of a committed target out of `Uncommitted state`, a staged edit counts as foreign even when its working copy matches HEAD; a local rename lists both paths; a re-review counts a path changed since the previous tree as committed; a rejected envelope names its missing or mismatched field) and in the foreign-edit label.
2. A calling review path that states its own default per-phase limit passes it with the request; it replaces three in the Round rule, and a count the user gave still wins. The manual round count also leaves out rounds whose recorded origin is `user-started` or `external`, as `round_budget.py` does.

## [0.0.22] - 2026-12-08

1. Handle proposal comparisons through local decision-only intake and record
   completed zero-finding rounds. A comparison that rejects both candidates
   leaves neither eligible. The execution adapter declines comparison archives.
2. Route a plan changed during external-review intake to planning and fresh review.

## [0.0.21] - 2026-12-02

1. Reports where the work goes next in words and by the `Route` field; the `Next step` line is gone, and the skill names no other skill. `Route` values are now `verification`, `spec change` or `plan change`; the adapter rejects the old values.
2. The description no longer ends by naming the devflow counterpart of the skill.
3. Binding migration: the old entrypoint `skills/cr-request/scripts/cross_agent_adapter.py` is gone; the new entrypoints are `skills/cr-request/scripts/owner_adapter.py` (role `review`) and `skills/cr-received/scripts/owner_adapter.py` (role `execution`). The two copies are identical and each reads its role from `metadata.owner-adapter-role`. A host updates `installed_root` (the skill directory) and `entrypoint` of each binding; the owner id `sentimony.agentic-workflow` and protocol v1 are unchanged. The paired-test variable `CROSS_AGENT_TEST_SOURCE` is replaced by `LAUNCHER_TEST_ENTRY` (path to the launcher script file).

## [0.0.20] - 2026-11-16

1. Description names the renamed `sentimony/skills` skill `received-review` (was `review-resolution`).

## [0.0.19] - 2026-11-16

1. `reply_disposition.py` accepts the finding headings the Auto Reviewer posts now: the colored glyph with `High`, `Medium` or `Low` (`$\color{green}◎$ Low R1-F1`), the older `\bigcirc` glyph and the badge image, besides the bold `**Minor** R1-F1` form. Each form maps to the ledger severity (`Critical`/`High`, `Important`/`Medium`, `Minor`/`Low`); a mismatch with the ledger still stops with `root_mismatch`.

## [0.0.18] - 2026-11-14

1. The per-phase round budget is counted by `cr-request/scripts/round_budget.py`; the skill points to it instead of repeating the phase rules. Behavior is unchanged (`20261030-0851`).

## [0.0.17] - 2026-11-13

1. Flat layout: reference files moved next to SKILL.md; no content change.

## [0.0.16] - 2026-11-13

1. `Next step` inside a review loop needs no user decision under `--auto`; agreed independent work starts in the same turn while a transition awaits the user (`20261024-2324`).
2. `## Scoped tree` recipe added to the shared `tree-fingerprint.md` copy.

## [0.0.15] - 2026-11-13

1. Description rewritten as a thesis followed by `Use when ...` without `You MUST`, cutting
   its context cost (`20261111-2220`).

## [0.0.14] - 2026-11-12

1. The automatic review budget is kept per phase, `document` (spec, plan, prose and their
   re-reviews) and `code` (implementation and its re-reviews), with the journal form
   `Round review <n>: [document|code] <cause>`; one explicit user round count covers both
   phases (`20261030-0851`).

## [0.0.13] - 2026-11-10

1. Name unexpected tracked or untracked changes left by a check, such as an updated
   snapshot or a formatter autofix, instead of accepting or reverting them silently, and
   treat a generic external API failure as unproven until the job, phase, operation, and
   durable readback are known (`20261029-2036`).

## [0.0.12] - 2026-11-09

1. Point Auto Reviewer transport references to the central contract.

## [0.0.11] - 2026-11-07 - [0.0.22](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.22)

1. Name the skill in the `Next step` line as inline code in the host's invocation form
   (`/<skill>` in Claude Code, `$<skill>` in Codex), with `none` kept plain (`20261024-2217`).

## [0.0.10] - 2026-11-04 - [0.0.20](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.20)

1. Require a repository search for old rule or contract wording, updates to applicable
   current copies, and the search command and result as resolution evidence.

## [0.0.9] - 2026-11-01

1. Use the shared manual/auto stage transition contract and return orchestrated results
   to resolve-issue; preserve current permissions, critical user decisions and delivery gates.

## [0.0.8] - 2026-11-01 - [0.0.17](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.17)

1. Preserve strict pre-execution review selection through a durable invocation binding.
2. Validate accepted fixes/commits against original evidence and capture post-fix
   identity separately; require fresh verification for the resulting tree.

3. Route explicit standalone delegation through the installed workflow owner adapter.
4. Require one current-task review with matching identity, original finding decisions
   and the return block; ask before ambiguous intake or block stale evidence.

5. Retire active cross-cr routes in favor of standalone cross-agent and its
   workflow owner, preserving review round and reviewer continuity.

## [0.0.7] - 2026-10-30

- Align review intake and gate evidence, and provide a bounded, idempotent host helper
  for authorized automatic REJECT replies.
- Keep accepted defer issues and replies authored by yngwald, with a separate API-only
  resolver acting as `github-actions[bot]` and independent completion readback before
  the gate closes; preserve source-author checks and accept earlier resolve actors.

## [0.0.6] - 2026-10-29

- `--auto` in the arguments starts the next local step (`verify`, `plan-craft`) in the
  same turn; it stops on a user decision, the Round rule, `ESCALATE`, `INCOMPLETE` or
  `BLOCKED`, and before the `finalize` choice; a chain that `finalize`, `cross-cr`, or
  `plan-craft` started returns to that skill.
- Each round's fixes and record lines are committed locally as
  `Address R<n> findings: <IDs>`, with only the session's own paths and under the commit
  policy of the user's and project's instructions.
- The Round rule counts only automatic rounds; a round the user starts past the limit runs
  once and is recorded with a `Ruling`; the same cause twice always escalates.
- An `ESCALATE` no longer holds back independent records, and it stays open in `Blocking`
  across rounds until a `Ruling: R<n>-F<k> escalation decided` line closes it.
- A `Ruling: R<n>-F<k> superseded by ...` line records an accepted fix that a later task,
  finding, or marker removed on purpose.
- Failing checks are classed as `caused by fix`, `pre-existing`, `environment`, `flaky`,
  or `tool unavailable`; only a passing check resolves a finding. A test is shown to fail
  without its fix in a temporary detached worktree, never with `git stash`.
- A ruling to leave code as it is leaves a durable trail (a comment by the line and, for
  the owner's decision or after the user's yes, a sentence in `AGENTS.md`); the return
  block gains `Durable rulings: <paths or none>`.
- Without a plan, record lines go to the spec's `## Verification record`, and appending
  there does not reset the spec's approval. The anchor uses the `## Committed tree`
  fingerprint recipe; a review of an uncommitted boundary keeps its identity only while
  `HEAD` and the uncommitted state (without the record host, by the same commands as
  `cr-request`) are unchanged. `Previous verification` is `stale` whenever `Changed paths`
  is not `none`, and only a `Commits` line that says `allowed` or `forbidden` answers the
  commit-policy question.
- The argument may be several review paths (the `cross-cr` findings line lists one per
  reviewer), or `PR #<n>`, the form the CI review's `Next step` line passes: the
  latest review on that pull request, the CI auto-review by default, read through a tool
  the user already configured.

## [0.0.5] - 2026-10-28

- The fingerprint recipe in `references/tree-fingerprint.md` records the full object ID
  (40 hex characters in a SHA-1 repository, 64 in a SHA-256 one) and removes its
  temporary index with a `trap` on exit.

## [0.0.4] - 2026-10-27

- The approval invariant says that after the new yes `plan-craft` revises the existing
  plan in place instead of writing a second one (review R1-F1 on PR #14).
- An accepted fix that materially changes an approved spec sets its `Status` back to
  `draft` in the same edit and routes to `specify`, which asks for a new explicit yes; a
  typo-level fix keeps `approved`. A new `Approval invariant` section is shared with
  `specify`, `plan-craft`, and `implement` (request 20261027-0206).
- Journal lines go inside the record's `text` block, before its closing fence, never
  after it (request 20261025-1800).

## [0.0.3] - 2026-10-27

- Rename only: the plugin `awf` is now `aw`; version bump only, the text is unchanged.

## [0.0.2] - 2026-10-22

- Description opens with "You MUST use this when", names the trigger contexts (review
  findings, PR comments, CI or static-analysis output, reviewer suggestions), and states
  that the skill replaces devflow review-resolution.
- Identity record gains `Tree: <fingerprint>` from the shared tree fingerprint recipe
  (`references/tree-fingerprint.md`); decisions are bound to it.
- The report ends with the chain return block (changed paths, previous verification,
  checks to rerun, re-review, blocking and deferred items, rulings, route) and a
  `Next step` line; a document variant covers spec and plan reviews.
- With a known plan, appends `Received`, `Ruling`, `Deferred`, and `Round` lines to its
  execution record.
- Step 8 uses the shared Round rule and the `Round review <n>` journal counter instead of
  its own limits; a re-review always goes to a fresh reviewer with a full brief.
- Idempotent repeat call on an already resolved review, reviewer-prefixed IDs
  (`R<n>-F<k>`, `R<n>-<reviewer>-F<k>`), owner and tracking place required for `DEFER`,
  triage order, a ruling for every set-aside row, and evidence forms for findings on a
  spec or plan.
- New `references/return.md`; cr-request result fields and dispositions move to
  `references/records.md` to keep the body short.

## [0.0.1] - 2026-10-18

- First release under this name; awf 0.0.2 shipped the same skill as `cr-receive`.
- Initial release: intake shaped by the cr-request result contract, anchoring findings to
  the reviewed target, one record per finding, separate verification of claim and remedy,
  five dispositions, dependency-ordered minimal fixes with per-finding evidence, a bounded
  re-review loop, and factual replies.

[0.0.9]: https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.18
