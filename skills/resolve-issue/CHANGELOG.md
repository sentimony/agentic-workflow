# Changelog

## [0.0.10] - 2026-12-31

1. Initialize a temporary Git repository for the read-only consultation integration test.

## [0.0.9] - 2026-12-29

1. Restrict delivery helper imports to allowed module and skill pairs inside the installed skill, including resolved symlink targets. Issue requirements remain planning data and cannot change delivery authority.

## [0.0.8] - 2026-12-19

1. Consultation routing words a critical question under auto the way the stage skills do: it goes once to each agent CLI the user configured as a consultant for the project, other than the active executor, and nothing is sent without such a configuration.

## [0.0.7] - 2026-12-08

1. Route selected external plan reviews through intake, including zero findings, before
   continuing implementation. Changed plan trees go back to planning after user approval.
2. Keep failed and reconciled skipped external plan intake at the intake gate without
   consuming a code round. Retain the reported route when normalizing a changed plan.

## [0.0.6] - 2026-12-02

1. `Route` of a `cr-received` result names the next stage through an explicit optional `route` field (`verification`, `spec change` or `plan change`; other values raise `ValueError`, absent keeps the old behaviour) stored in the stage record: `verification` continues to `verify`; a passed `cr-received` record with `spec change` or `plan change`, live or reconciled by the host after an interruption, moves `current_stage` to `specify` or `plan-craft` with status `awaiting-user` (even under `--auto`, record and evidence kept); only the answer `Continue` resumes the run there, and any other answer blocks it before that stage starts. Stage results are read from explicit fields, never from a next-step line.
2. The host binding entrypoints are `skills/cr-received/scripts/owner_adapter.py` and `skills/cr-request/scripts/owner_adapter.py`, each `installed_root` being that skill's own directory; the launcher name is dropped from the consultation text.

## [0.0.5] - 2026-11-13

1. Flat layout: reference files moved next to SKILL.md; no content change.
2. Fix invalid YAML frontmatter in resolve-issue description, skipped by installers since 0.0.27.

## [0.0.4] - 2026-11-13

1. Description rewritten as a thesis followed by `Use when ...` without `You MUST`, cutting
   its context cost (`20261111-2220`).

## [0.0.3] - 2026-11-07 - [0.0.22](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.22)

1. State in intake that a missing issue argument makes the skill ask which issue to
   take and stop (`20261003-1418`).

## [0.0.2] - 2026-11-04 - [0.0.20](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.20)

1. Avoid a hard-coded version in the current local boundary.

## [0.0.1] - 2026-11-01

1. Connect the actual installed G3 gates, canonical evidence and cleanup to explicit
   trusted project callbacks. Configured auto runs can finish delivery and learnings;
   default scope and unknown project production contracts remain blocked.
2. Persist action intents before callbacks; reconcile unknown PR/merge/deployment
   outcomes before retries, preserve manual permissions and require bound health proofs
   or explicit nonproduction skip evidence. Native/live acceptance remains unverified.
   Ready uses current local independent review and fresh local checks; bounded waiting
   can obtain forge review before merge. Reconcile pending merge before checking a new
   attempt's base. Carry current host workspace ownership to G3 and recover completed
   cleanup through persisted resource bindings and independent post-deletion readback.

3. Classify document writes and same-tree bookkeeping through host stage policy;
   persist consultation batch/in-flight progress and block incomplete question recovery.

4. Reconcile measured post-edit targets and terminal stage results safely; archive
   stale target questions and retain completed consultation evidence on cancellation.

5. Prepare issue intake, durable pre-delivery state/handoff and manual/auto stage transitions.
6. Route bounded read-only consultations through the installed standalone core while keeping
   product decisions and invocation permissions with the host/user.
7. Keep native host coverage and full production acceptance unverified until live
   evidence exists. This release records local contract coverage only.

[0.0.1]: https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.18
