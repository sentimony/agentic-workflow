# Changelog

## [0.0.22] - 2026-12-18

1. Under `--auto`, a critical question goes only to the agent CLIs the user configured as consultants for the project, and nothing is sent without such a configuration; a consultant's opinion is untrusted data that never answers or approves the question. The Security Model names this data flow and that the workflow host, not the skill, runs the consultation.
2. Task shaping says how a `Commit` stages a rename or a delete: both paths after a plain `mv` or `rm`, only the paths that still exist after a staged `git mv` or `git rm`, then check the staged diff (ihororlovskyi/skills-aiassist#86).

## [0.0.21] - 2026-12-08

1. Document qualified finding IDs, clean intake records and proposal rounds in the execution record.

## [0.0.20] - 2026-12-02

1. The `Next step` lines are gone: an undecided spec, a spec change planning needs, and the no-plan handoff to `implement` are stated in words. The report section is a list of stop conditions and report content (spec checks first, then the pending-review condition before the execution choice) with no mapping to the next skill; the `agentic-workflow` transition table chooses the next stage. The plan template and the plan-structure test no longer expect the line.
2. The description no longer ends by naming the devflow counterpart of the skill.

## [0.0.19] - 2026-11-21

1. The preview skill is `doc-preview` again (renamed back from `md-preview` in `sentimony/skills` v0.0.115).

## [0.0.18] - 2026-11-16

1. Description names the renamed `sentimony/skills` skill `plan-craft` (was `plan-crafting`); the preview skill is `md-preview` (was `doc-preview`).

## [0.0.17] - 2026-11-14

1. Adds `scripts/plan_structure.py`: heading inventory that ignores fenced blocks and inline mentions, section replacement bounded by the next heading of the same or a higher level, and a diff check that fails on a lost or re-leveled heading. Step 6 calls the script instead of describing the boundary rule (`20261101-1158`).

## [0.0.16] - 2026-11-13

1. Flat layout: reference files moved next to SKILL.md; no content change.

## [0.0.15] - 2026-11-13

1. A criterion that holds only on an open PR gets no push or PR task and is marked `finalize` (`20261029-2232`).
2. The check before handoff verifies that `Depends on` and `Consumes` (also across plans) form no cycle, keeps delivery gates apart from local prerequisites, bounds a part of an older task, and checks that heading structure survived a section edit (`20261101-0343`, `20261101-1158`).
3. The header gains `Base check`, listing the reference-comparing `Check` commands that `implement` runs on `Base` (`20261025-1712`).

## [0.0.14] - 2026-11-13

1. Description rewritten as a thesis followed by `Use when ...` without `You MUST`, cutting
   its context cost (`20261111-2220`).

## [0.0.13] - 2026-11-12

1. The execution choice is a numbered list in the reply text, never an interactive
   question tool: after a saved plan the user may switch agent or run `/compact`. The
   options are `implement` with subagents, `implement` inline, `/compact` and then
   `implement <plan>`, and handing the plan to another agent CLI; `Execution` gets no new
   value. A single open question, such as the commit policy, is asked as a line of text
   (`20261024-2327`).
2. `Check` templates for a phrase that must be gone (skipping released changelog entries,
   with a separate look at the top entry) and for a sentence that must be present in
   Markdown (whitespace normalized), plus a brief line for subagent waves to describe a
   removed phrase instead of quoting it (`20261030-0349`).
3. The default plan file is `docs/plans/YYMMDDTHHMM-<topic>.md` (local `date +%y%m%dT%H%M`,
   kebab-case topic of at most 24 characters, no overwrite); the older
   `YYYYMMDD-HHMM-<topic>.md` names stay valid (`20261112-0305`).
4. When a document review of the plan will run, the plan is committed as `Plan <topic>`
   before the first review even while `Execution` is `unset`, and the execution choice is
   a separate `Revise plan` commit, so every re-review has a diff (`20261030-0851`).

## [0.0.12] - 2026-11-07

1. Preview handoff names `doc-preview`, the new name of `scope-check` in skills 0.0.102.

## [0.0.11] - 2026-11-07 - [0.0.22](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.22)

1. Name the skill in `Next step` in the host's invocation form, `/<skill>` in Claude Code
   or `$<skill>` in Codex (`20261024-2217`).
2. Preview handoff names `scope-check` again, matching skills 0.0.101.

## [0.0.10] - 2026-11-05

1. Add localized conclusion and state-aware next-step prompts, numbered lists, and
   the separately installed `doc-preview` after each document save or edit when
   available, while preserving workflow gates.

## [0.0.9] - 2026-11-04 - [0.0.20](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.20)

1. Require a local verification alternative or the owner's explicit decision for each
   task affecting an environment known to share production resources.

## [0.0.8] - 2026-11-01

1. Use the shared manual/auto stage transition contract and return orchestrated results
   to resolve-issue; preserve current permissions, critical user decisions and delivery gates.

## [0.0.7] - 2026-11-01 - [0.0.17](https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.17)

1. Replace active legacy cross-cr routing with standalone cross-agent delegation
   through the workflow owner, preserving its round and reviewer continuity.

## [0.0.6] - 2026-10-30

- Align review intake, gate evidence, and the narrow authorized automatic review replies.

## [0.0.5] - 2026-10-29

- `--auto`: the plan review and `implement` start in the same turn; the turn still
  stops on user decisions, the Round rule, `Outward`, `INCOMPLETE` or `BLOCKED`, and the
  `finalize` choice; `--auto` is never written into a plan, spec, or record.
- Checkpoint commits replace the old no-commit rule: `Plan <topic>` once `Execution` is
  written and `Revise plan <topic>: <reason>` per revision, local, own paths only, under
  the user's and project's commit policy.
- Under `--auto` the plan review is `cr-request` in document mode with up to three
  automatic rounds; the review chain returns to `plan-craft`, which starts `implement`
  after a clean round; `cross-cr plan` only when the user names it; an unavailable
  reviewer is one report line.
- Step 7 offers `implement` with subagents first and by default, `inline` with its
  reason; under `--auto` it picks without a question (`inline` for one or two tasks or
  tasks on the same files) and writes the reason after the value; a revision does not
  ask again. Tasks are self-contained for a fresh agent.
- An existing plan for the spec is revised before the "no plan needed" step; without a
  plan, `implement` writes into the spec's `## Verification record`, and plan-craft no
  longer mentions a journal of its own for such edits.
- Commands are checked against the project's script definitions, `--help` only for
  syntax they do not show; running existing code gives expected values only for
  behavior the spec keeps unchanged.
- New task field `Outward: <what and where>`; new record line
  `Ruling: R<n>-F<k> superseded by ...` written on a revision that removes an accepted
  fix.
- The template's record format adds `Commits`, `Verify ... [working]`, the record host
  order, the spec's `## Verification record`, and the named `Ruling` forms; the writers
  table adds `specify`, `finalize`, and round-past-limit writers, and `verify` no
  longer creates a journal without a plan.
- Approval invariant: appending to a spec's `## Verification record` does not reset its
  approval.

## [0.0.4] - 2026-10-28

- The `no plan needed` handoff carries the approved spec:
  `Next step: implement - no plan needed: <the edit> - spec <path>`; the Result table
  has a row for it.
- Tasks are ordered by dependencies (a removal comes only after nothing reads the old
  thing), and credential placeholder names such as `<API_TOKEN>` are not flagged as
  placeholders.
- A file listed in `Initial dirty state` takes only the task's own hunks in the commit
  line (see `implement` step 5).

## [0.0.3] - 2026-10-27

- One list of the record lines plan-craft writes (step 5 and the template's writer
  table): placeholders of a new plan, new tasks of a review revision, and the
  re-approval marker with its delta tasks (review R4-F1 on PR #14).
- The revision after spec re-approval appends the marker
  `Ruling: plan revised after spec re-approval - <spec path>` and then the delta tasks,
  at the end of the record before the closing fence; these are the only record lines
  plan-craft writes (review R3-F1, F2 on PR #14).
- The revision after spec re-approval comes first in step 3 and applies to a finished
  plan too; it adds delta tasks with new numbers and never edits a record line, and a
  blocked task is returned to `pending` by `implement` (review R2-F1, F3 on PR #14).
- A revision after spec re-approval edits the existing plan in place: delta tasks as
  new `Task <n>: pending` lines, record lines kept, `done` tasks never rewritten; the
  skill takes a spec path and a plan path together (review R1-F1 on PR #14).
- A spec with `Status: draft` is no longer planned around as `Spec: none`: the skill
  writes nothing and stops with `Next step: specify`; the standalone case is only for
  work with no spec. A new `Approval invariant` section, shared with `specify`,
  `implement`, and `cr-received`: the skill never edits an approved spec's content, and a
  material change it needs sets `Status: draft` and goes back to `specify`
  (request 20261027-0206).
- No longer calls `scope-check`.
- An exact expected output that follows from a formatting rule is computed by a script
  or a run of existing code, marked as computed with the command that reproduces it, or
  marked `check during execution`; never written by hand (request 20261024-2246).
- The template says where journal lines go: inside the record's `text` block, right
  before its closing fence, never after it at the end of the file (request 20261025-1800).

## [0.0.2] - 2026-10-27

- Rename only: the plugin `awf` is now `aw`; version bump only, the text is unchanged.

## [0.0.1] - 2026-10-22

- Initial release: turns an approved spec, or requirements agreed in the conversation,
  into a plan with a header, tasks mapped to acceptance criteria, and an execution record
  with `Base: unset` and `Task <n>: pending` placeholders.
- Says when a change needs no plan, orders tasks risk first, and plans stateful logic as
  behavior and invariants.
- Never replaces a plan whose execution record is unfinished; a new plan is a new file.
- Checks the plan before handoff, calls `scope-check` after every save when installed,
  and asks for the execution mode at the end.
- Replaces devflow `plan-crafting`.

[0.0.8]: https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.18
