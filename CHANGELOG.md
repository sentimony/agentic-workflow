# Changelog

The historical entries below were reconstructed from annotated release tags and
Git commit subjects. Skill changelogs retain the detailed skill history.

## [0.0.43] - 2027-01-01

1. resolve-issue 0.0.9: the delivery bridge loads only its three helper modules, each from its own skill beside `resolve-issue`. A path or symlink that leads out of that skill is refused before its code runs, and a failed import leaves no module behind. Install `finalize` and `implement` the same way as `resolve-issue`: a copied `resolve-issue` beside a linked `finalize` or `implement` now stops with an error (#83, ihororlovskyi/skills-aiassist#543).
2. resolve-issue 0.0.9: the Security Model says that issue requirements feed the specification and the plan, and that issue text cannot change the target, permissions, merge, deploy or cleanup authority (#83).
3. resolve-issue 0.0.10: the test of a read-only consultation prepares a Git repository, which the paired launcher asks for. The skill works as before (#85).
4. `AGENTS.md` asks to open `agent-cli-gotchas` before writing a brief for an agent too (#84).
5. `scripts/foreign-skills.json`: the snapshot of foreign skill names follows the current `main` of `sentimony/skills` and `sentimony/cross-agent`; it adds `reverse-cross-review`.

## [0.0.42] - 2026-12-28

1. cr-request 0.0.31: the owner adapter lists the changed files in the brief and compares the reviewer's stated count with the target; an incomplete count is returned to the host as a coverage gap (ihororlovskyi/skills-aiassist#394).
2. cr-received 0.0.25: identical adapter copy; intake sees an incomplete count and does not report such a round as clean (ihororlovskyi/skills-aiassist#394).

## [0.0.41] - 2026-12-19

1. specify 0.0.19, plan-craft 0.0.22, implement 0.0.21, verify 0.0.20, cr-request 0.0.30, cr-received 0.0.24, finalize 0.0.20: under `--auto` a critical question goes only to the agent CLIs the user configured as consultants, and each Security Model names that data flow and that the workflow host, not the skill, runs the consultation.
2. resolve-issue 0.0.8: consultation routing uses the same wording for a critical question under auto.
3. specify, plan-craft, verify, cr-request, cr-received, finalize: the direct route of specify names the implementation stage, verify and cr-received reports end without an advisory closing line, finalize states the return to `pr` after the work-on-base verify run under `--auto`, plan-craft gains a staging recipe for renames and deletes, and the review adapter accepts any dash after an axis verdict and prints both counts on a mismatch.
4. `scripts/check_skill_refs.py` fails when an own skill name also appears in the foreign skill snapshot.

## [0.0.40] - 2026-12-12

1. cross-cr 0.0.7: a standalone run uses ten automatic rounds per phase, runs findings intake and repeat rounds itself, and accepts `--agent`, `--model` and `--effort` as the flag form of a reviewer group.
2. cr-request 0.0.29 and cr-received 0.0.23 (identical adapter copy): `round_budget.py --phase-limit`, committed targets beside foreign dirty files, missing worktree imports reported as coverage gaps, clearer envelope errors and numbered findings.
3. agentic-workflow 0.0.4: index the standalone external review loop.

## [0.0.39] - 2026-12-08

1. cross-cr 0.0.6: restore the optional external plan and code-review route with intake after every completed round (#73).
2. reverse-cross-cr 0.0.1: compare Codex and Claude Code proposals with a verified read-only Antigravity reviewer before decision-only intake and host application (#74).
3. Preserve normal review and intake ownership. Add proposal journal entries and code-phase budget accounting without granting source review credit to candidate evidence.

## [0.0.38] - 2026-12-07

1. finalize 0.0.19: `squash` passes the PR title and body to the merge explicitly (`--subject`, `--body-file`), so the PR description becomes the squash commit body; `pr-body.md` writes the body for that use (#71).

## [0.0.37] - 2026-12-02

1. agentic-workflow 0.0.2: the `description` is quoted, so the frontmatter parses as YAML; in 0.0.36 a host could skip the skill. The text is unchanged.

## [0.0.36] - 2026-12-02

1. agentic-workflow 0.0.1: new index skill with the order of the stages, a transition table for each result, and the skill each `cr-received` `Route` type leads to. It replaces the `Next step` lines.
2. cr-request 0.0.27, cr-received 0.0.21, finalize 0.0.18, implement 0.0.19, plan-craft 0.0.20, specify 0.0.18, verify 0.0.18, resolve-issue 0.0.6, resolve-pr 0.0.2, resolve-ci 0.0.2, resume-task 0.0.2: no skill prints a `Next step` line any more; a stop or a hand-over is stated in words, and specify no longer writes the `Next step` prompt into the spec.
3. The skills of this plugin name no skill of another plugin (`sentimony/skills`, `sentimony/cross-agent`), and cr-request and cr-received name no other skill at all; roles are described instead ("another agent CLI, when available", "a skill that records the session's lasting learnings, when one is installed").
4. cr-request 0.0.27, cr-received 0.0.21, finalize 0.0.18, implement 0.0.19, plan-craft 0.0.20, specify 0.0.18, verify 0.0.18: the description no longer ends by naming the devflow counterpart.
5. Binding migration: the old entrypoint `skills/cr-request/scripts/cross_agent_adapter.py` is gone; the new entrypoints are `skills/cr-request/scripts/owner_adapter.py` (role `review`) and `skills/cr-received/scripts/owner_adapter.py` (role `execution`). The two copies are identical and each reads its role from `metadata.owner-adapter-role`. A host updates `installed_root` (the skill directory) and `entrypoint` of each binding; the owner id `sentimony.agentic-workflow` and protocol v1 are unchanged. The paired-test variable `CROSS_AGENT_TEST_SOURCE` is replaced by `LAUNCHER_TEST_ENTRY` (path to the launcher script file).
6. cr-received 0.0.21: `Route` values are now `verification`, `spec change` and `plan change`; the adapter rejects the old values. resolve-issue 0.0.6 maps them to the next stage.
7. CI: the new step `Check skill references` (`scripts/check_skill_refs.py`) fails on a forbidden skill name; `test_no_next_step.py` replaces `test_next_step_contract.py`, and `test_adapter_copies.py` checks that the two adapter copies stay identical.
8. Pin shared-auto-reviewer v0.0.19 by commit SHA in the CI caller (#66).

## [0.0.35] - 2026-12-01

1. cr-request 0.0.26: a clean review names `verify` or `finalize` in `Next step` only when that skill is installed; otherwise the line is `Next step: none - review is clean; <skill> not installed`. A closing line the caller specifies is unchanged.

## [0.0.34] - 2026-11-21

1. cr-request 0.0.25: Standalone delegation lists the adapter commands and the `origin external` rule for a direct run; the adapter no longer fails `prepare` on an apostrophe, quote or trailing backslash in the assignment text; `validate` says a missing label is missing from the reviewer response.
2. plan-craft 0.0.19, specify 0.0.17: the preview skill is `doc-preview` again (`sentimony/skills` v0.0.115).

## [0.0.33] - 2026-11-16

1. Follow the 14 skill renames in `sentimony/skills` (not yet released there): specify 0.0.16, cr-received 0.0.20, cr-request 0.0.24, finalize 0.0.17, implement 0.0.18, plan-craft 0.0.18 and verify 0.0.17 use the new names in descriptions and bodies (`md-preview`, `received-review`, `request-review`, `verify-gate`, `subagents-implement`).

## [0.0.32] - 2026-11-16

1. cr-received 0.0.19: `reply_disposition.py` recognizes the glyph finding headings (`$\color{green}◎$ Low R1-F1`) next to the bold ones, so a REJECT reply no longer stops with `root_mismatch` on current Auto Reviewer threads.
2. `skills.sh.json`: resolve-pr, resolve-ci and resume-task join the Skills group; the Renamed skills group becomes Deprecated, names what was renamed or moved where, and gains `session-learnings`.

## [0.0.31] - 2026-11-15

1. session-learnings 0.0.15 leaves this plugin and continues as 0.0.16 in the `skills` plugin (sentimony/skills v0.0.112); finalize 0.0.16 and implement 0.0.17 name it "when installed".
2. cr-request 0.0.23: `brief_metrics` is always in the owner adapter `prepare` payload (cross-agent 0.0.12 accepts it; `--metrics` does nothing), and prior dispositions carry the author of each row (`20261112-1757`).
3. Do not merge before sentimony/skills v0.0.112 and cross-agent v0.0.12 are tagged.

## [0.0.30] - 2026-11-14

1. verify 0.0.16, finalize 0.0.15: `Verify` carries a context digest, and the delivery gate is one checked procedure (`record_gate.py`) covering tree, context, code review and open blockers.
2. cr-request 0.0.22, cr-received 0.0.18, plan-craft 0.0.17, implement 0.0.16: working-tree target in the owner adapter, round-budget counter, plan structure check, snapshots of initially dirty files.
3. New contract tests for the review-loop `Next step` sentences and the entry-point skills.
4. Requests: `20261028-2301`, `20261029-2037`, `20261101-1158`, `20261107-0020`, `20261030-0851`, `20261024-2324`, `20261031-1944`.

## [0.0.29] - 2026-11-13

1. Flat layout: reference files of cr-received 0.0.17, cr-request 0.0.21, finalize 0.0.14, implement 0.0.15, plan-craft 0.0.16, resolve-issue 0.0.5, session-learnings 0.0.15, specify 0.0.15 and verify 0.0.15 moved next to `SKILL.md` (33 files, no `references/` directories); links, the fingerprint-copies test and the cr-request adapter path updated; no content change.
2. Fix invalid YAML frontmatter in resolve-issue description, skipped by installers since 0.0.27.
3. Request: `20261111-2225`.

## [0.0.28] - 2026-11-13

1. verify 0.0.14, finalize 0.0.13, specify 0.0.14, cr-request 0.0.20, cr-received 0.0.16:
   `deferred to finalize` status and `(after finalize)` criteria, forge identity preflight,
   squash gate with named reviewers, scoped tree fingerprint for task subagents, planless
   verify reads clean reviews, review loops continue without pauses.
2. plan-craft 0.0.15, implement 0.0.14, session-learnings 0.0.14: dependency-graph and
   document-structure checks, `Base check` with reference gates, measured task time and
   actionable blocker reports, chain size measured before approve and before recording.
3. New entry-point skills resolve-pr, resolve-ci and resume-task 0.0.1.
4. Requests: `20261029-2232`, `20261026-2320`, `20261027-0338`, `20261029-2037`,
   `20261024-2324`, `20261101-0351`, `20261029-2038`, `20261101-0343`, `20261101-1158`,
   `20261025-1712`, `20261030-0953`, `20261003-0944`, `20261024-0224`, `20261031-1944`.

## [0.0.27] - 2026-11-13

1. specify 0.0.13, plan-craft 0.0.14, implement 0.0.13, resolve-issue 0.0.4,
   session-learnings 0.0.13: descriptions are a thesis followed by `Use when ...` without
   `You MUST`, which lowers their always-loaded token cost (`20261009-2359`,
   `20261111-2220`).
2. `AGENTS.md` drops the interim note: every agentflow description now follows the thesis and
   `Use when` shape, and those with a devflow counterpart end with `Replaces devflow ...`.

## [0.0.26] - 2026-11-13

1. cr-request 0.0.19, cr-received 0.0.15, verify 0.0.13, finalize 0.0.12: descriptions are a
   thesis followed by `Use when ...` without `You MUST`, which lowers their always-loaded
   token cost (`20261111-2220`).
2. `AGENTS.md` records the description pattern; the other agentflow skills follow in later
   releases.

## [0.0.25] - 2026-11-12

1. cr-request 0.0.18: the owner adapter embeds the review diff for a reviewer without a
   shell when the host asks (size, hash, left-out paths, 262144-byte limit, reverse-apply
   check), `--exclude` and `previous_tree`; narrower re-review briefs and a re-review diff
   for a reviewer in an isolated clone; review budgets per phase (document and code);
   whitespace of a prepared target through a private index; a note on planned error tests
   in the failure-paths lens.
2. cr-received 0.0.14: review budgets per phase.
3. verify 0.0.12: an unruled weakening that breaks no claim gives `INCOMPLETE` owned by the
   user without a `Round verify` line; whitespace of a `working` run through a private index.
4. plan-craft 0.0.13: the execution choice is a numbered list in the reply text (with
   `/compact` and a hand-off to another agent CLI), `Check` templates, the plan is committed
   before its first document review, and new plan files are `YYMMDDTHHMM-<topic>.md`.
5. specify 0.0.12: decisions are asked as a numbered list in the reply text, and new spec
   files are `YYMMDDTHHMM-<topic>.md`.

## [0.0.24] - 2026-11-10

1. The three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`) replace
   the root `plugin.json` (standard layout). A `git-subdir` marketplace source with
   `path: "."` installs only top-level files in Claude Code 2.1.322, so the marketplace
   pins the plugin with a `url` source. `check_plugin_layout.py` requires all three
   manifests and rejects a root `plugin.json`.
2. `skills.sh.json` lists `cross-cr` under Renamed skills.
3. session-learnings 0.0.12: the `argument-hint` is `[triage]`, confidence is separated
   from `Check`, and the report names broader triage-due conditions.
4. cr-received 0.0.13: side effects of checks and generic external API failures.

## [0.0.23] - 2026-11-07

1. specify 0.0.11 and plan-craft 0.0.12: the preview handoff names `doc-preview`,
   matching skills 0.0.102, where `scope-check` is renamed to `doc-preview`
   (`20261031-2038`).
2. `skills.sh.json` lists the old name `cr-receive` of `cr-received` in a new Renamed skills
   group.
3. session-learnings 0.0.11, implement 0.0.12 and cr-request 0.0.17: follow the renames
   `maintaining-agent-context` to `agent-instructions` and `context-transfer` to
   `transfer-context`.
4. The devflow replacement list names `plan-execution` and `plan-orchestration`, the new names of
   `inline-plan-dev` and `subagent-plan-dev` in skills 0.0.102, together with the earlier names.
5. cr-request 0.0.17 and cr-received 0.0.12: Auto Reviewer presentation, footer, ledger,
   and transport rules move to `sentimony/github-workflows`; cr-request keeps the generic
   review contract and follows caller-specified output requirements.

## [0.0.22] - 2026-11-07

1. The root `plugin.json` is the only plugin manifest: it carries `skills` and the Codex
   `interface` under `extensions.com.openai`; no hidden manifests remain. Claude Code,
   Codex and Antigravity installed the plugin and invoked a skill from it (host-matrix-v2).
2. cr-request 0.0.16: add a prose-only review kind (`20261003-0939`).
3. plan-craft 0.0.11, cr-received 0.0.11, verify 0.0.11, specify 0.0.10, finalize 0.0.11
   and implement 0.0.11: name the skill in `Next step` in the host's invocation form,
   `/<skill>` in Claude Code or `$<skill>` in Codex (`20261024-2217`).
4. specify 0.0.10 and plan-craft 0.0.11: the preview handoff names `scope-check` again,
   matching skills 0.0.101.
5. session-learnings 0.0.10: `triage --auto` runs as plain `triage` (`20261003-1418`).
6. resolve-issue 0.0.3: without an issue argument, ask which issue to take and stop.

## [0.0.21] - 2026-11-05

1. specify 0.0.9 and plan-craft 0.0.10: add localized conclusion and state-aware
   next-step prompts and numbered lists; use separately installed `doc-preview` after
   document saves and edits when available.

## [0.0.20] - 2026-11-04

1. cr-received 0.0.10: when a fix changes rule or contract wording, search for the old
   wording and update the current copies, with the search and its result as evidence.
2. cr-request 0.0.15: review the whole document when a re-review has no usable diff.
3. finalize 0.0.10: the PR body template keeps only current reviewer-relevant decisions.
4. implement 0.0.10: report the ordered task checklist after each confirmed completion.
5. plan-craft 0.0.9: tasks touching environments with shared production resources need a
   local verification alternative or an owner decision.
6. session-learnings 0.0.9: verify the full import chain before reporting `import`.
7. specify 0.0.8: separate locally verifiable acceptance criteria from PR or remote state.
8. verify 0.0.10: initialize required submodules at their pinned commits in a clean clone.
9. resolve-issue 0.0.2: the local boundary text no longer hard-codes the version.

## [0.0.19] - 2026-11-04

1. Keep implement pending evidence and the cr-request local archive under the private
   `~/.sentimony` store instead of the project; refuse an unusable HOME, a HOME inside
   the project or a linked worktree, Git environment overrides and a dangling `.git`.
2. cr-request 0.0.14: callback assertions, re-review status lines and an invocable
   Next step.
3. session-learnings 0.0.8: harden triage and size reporting, and exclude ignored
   fixtures from the size recipe.
4. Record the path-based PendingStore checks as an accepted trade-off.

## [0.0.18] - 2026-11-01

1. Add resolve-issue 0.0.1 with durable issue orchestration, current host authority,
   configured G3 delivery, canonical evidence and post-deletion recovery.
2. Unify manual/auto stage transitions while preserving product decisions, review
   policy, fresh verification and the published G3 delivery and cleanup guards.
3. Keep native hosts, real adapters and full production acceptance unverified
   under issues 29, 30 and 31; local fixtures prove their bounded contracts.

## [0.0.17] - 2026-11-01

1. Retire embedded cross-cr and integrate the separately installed cross-agent 0.0.1
   through a versioned workflow owner adapter.
2. Preserve immutable review provenance, opaque intake binding and separately measured
   post-action identity.
3. Update cr-request 0.0.12, cr-received 0.0.8, plan-craft 0.0.7 and verify 0.0.8
   without changing delivery contracts.
4. Native pair installation and live resume remain unverified:
   https://github.com/sentimony/agentic-workflow/issues/31.

## [0.0.16] - 2026-11-01

1. Isolate mutable verification dependencies and require fresh project checks for
   hostless ready PRs, bound to the current committed target.
2. Separate fresh local readiness from strict merge eligibility: remote jobs can start
   after ready, unknown policy stays unknown, and merge waits for applicable checks.
   Add finite deadlines and target guards before checks, ready, waiting and pinned merge.
3. Preserve post-merge task evidence through authorized own-comment readback and an
   ignored durable pending store, without editing tracked plan/spec content on base.
4. Require captured ownership and canonical evidence for transferred duplicate-hunk
   removal. Guard branch/workspace disposal separately with current authority,
   integration or retention, local data checks and explicit trusted task inventory.
   No-task local/committed work needs no fabricated patch, PR or deployment; unknown
   inventory and actual pending evidence block disposal. Preserve foreign staging.
   Block whole-clone removal with common Git storage inside its removal root; linked
   worktrees need surviving common storage and retaining refs outside that root.
5. Add offline integration coverage and CI discovery-count guards. Live forge and
   production validation, installation migration and native evals remain unverified;
   owner-accepted follow-ups: https://github.com/sentimony/agentic-workflow/issues/29
   and https://github.com/sentimony/agentic-workflow/issues/30.

## [0.0.15] - 2026-11-01

1. Rename the plugin identity and active command namespaces from aw to agentflow,
   retaining the repository, skill names and legacy state identifiers.
2. Document explicit uninstall/reinstall migration without a duplicate alias plugin.
3. Update cross-cr 0.0.5, finalize 0.0.7 and session-learnings 0.0.6 references.
4. Native migration evidence remains unverified; owner-accepted follow-up:
   https://github.com/sentimony/agentic-workflow/issues/29.

## [0.0.14] - 2026-11-01

1. Move the aw plugin and its unchanged skills to the repository root.
2. Add portable and Antigravity manifests alongside the Claude Code and Codex manifests.
3. Validate root discovery and preserve historical pinned review-skill loading.
4. Native installation, invocation, scratch authorization and migration evidence
   remain unverified under the owner-approved release exception; follow-up:
   https://github.com/sentimony/agentic-workflow/issues/29.

## [0.0.13] - 2026-11-01

1. Refactor cross-cr 0.0.4 into a compact entrypoint and linked workflow details,
   preserving its contract and adding body-size, link, and heading regression checks.
2. Include review-operation documentation (#21) and shared reviewer-package alignment
   (#24), integrated before the cross-cr refactor.

## [0.0.12] - 2026-10-30

Release tag: `v0.0.12` (`1da49d402e41b47d41fa0a381d2c02f6e0c1eaef`).

1. Tag summary: aw 0.0.12: cr-received 0.0.7, cr-request 0.0.11, cross-cr 0.0.3,
   finalize 0.0.6, implement 0.0.6, plan-craft 0.0.6, specify 0.0.6, verify 0.0.6.
2. Unify review cycles and isolate thread resolution (#20).

## [0.0.11] - 2026-10-30

Release tag: `v0.0.11` (`49a4056bcd62df4a2715dd0aff22631f01789a2b`).

1. Tag summary: aw 0.0.11: specify 0.0.5, plan-craft 0.0.5, implement 0.0.5, verify
   0.0.5, cr-request 0.0.10, cr-received 0.0.6, cross-cr 0.0.2, finalize 0.0.5,
   session-learnings 0.0.5.
2. Compact yngwald reviews with inline comments and the latest cr-request (#17).
3. aw 0.0.11: --auto chain, checkpoints, verification record, CI footer (#16).

## [0.0.10] - 2026-10-29

Release tag: `v0.0.10` (`60202753592e77b0c2efecd36dd9e812d15381a5`).

1. Tag summary: aw 0.0.10: specify 0.0.4, plan-craft 0.0.4, implement 0.0.4, verify
   0.0.4, finalize 0.0.4, cr-request 0.0.9, cr-received 0.0.5.
2. Release aw 0.0.10: external audit fixes for the aw chain (#15).

## [0.0.9] - 2026-10-27

Release tag: `v0.0.9` (`612e6617904df3deb38dc84808e3b673be8921df`).

1. Tag summary: aw 0.0.9: cr-received 0.0.4, cr-request 0.0.8, finalize 0.0.3, implement
   0.0.3, plan-craft 0.0.3, specify 0.0.3, verify 0.0.3.
2. Release aw 0.0.9: specify rounds, approval invariant, no own marketplace.

## [0.0.8] - 2026-10-27

Release tag: `v0.0.8` (`873431d9eb6127a54cff512dcd7979c2396c910a`).

1. Tag summary: aw 0.0.8: cr-received 0.0.3, cr-request 0.0.7, cross-cr 0.0.1, finalize
   0.0.2, implement 0.0.2, plan-craft 0.0.2, session-learnings 0.0.4, specify 0.0.2,
   verify 0.0.2.
2. Release aw 0.0.8: rename awf to aw, add cross-cr 0.0.1 (#13).

## [0.0.7] - 2026-10-27

Release tag: `v0.0.7` (`02a24b46148be6106ed63841b42d28ce885cd523`).

1. Tag summary: awf 0.0.7: session-learnings 0.0.3.
2. Review footer with duration and Next step last; pin cr-request v0.0.6 (#10).
3. Check the full Next step line format in the review validator (#11).
4. Release awf 0.0.7: session-learnings 0.0.3 for subagents (#12).

## [0.0.6] - 2026-10-26

Release tag: `v0.0.6` (`1e151554148db6086fbb6a1f17374508cc321664`).

1. Tag summary: awf 0.0.6: cr-request 0.0.6.
2. Align Claude review: cap auto reviews, SHA concurrency, hide .claude (#7).
3. Cancel outdated Claude reviews per PR, drop nested CLAUDE.local.md (#8).
4. Release awf 0.0.6: cr-request footer order for CI reviews (#9).

## [0.0.5] - 2026-10-26

Release tag: `v0.0.5` (`9f4b16728d4e4613e9ca55430838b96604d9dd2a`).

1. Tag summary: awf 0.0.5: cr-request 0.0.5.
2. Split Claude review into gate, review, and publish jobs (#5).
3. Release awf 0.0.5: cr-request headless reviewer and versioned signature (#6).

## [0.0.4] - 2026-10-24

Release tag: `v0.0.4` (`a5cf04b2d5d72d6fa624bdb46223f1ada6a2047a`).

1. Tag summary: awf 0.0.4: cr-received 0.0.2, cr-request 0.0.4, finalize 0.0.1,
   implement 0.0.1, plan-craft 0.0.1, session-learnings 0.0.2, specify 0.0.1, verify
   0.0.1.
2. Add the awf workflow chain and update review and learnings skills (#4).

## [0.0.3] - 2026-10-18

Release tag: `v0.0.3` (`132a003019d2a8bb467079364b9b6695462cfe9a`).

1. Tag summary: awf 0.0.3: cr-received 0.0.1, cr-request 0.0.3, session-learnings 0.0.1.
2. Release awf 0.0.3: cr-received, session-learnings 0.0.1, auto review on cr-request
   v0.0.2 (#3).

## [0.0.2] - 2026-10-18

Release tag: `v0.0.2` (`006400f88d768452a9aa07c6736bbbb7bb5d55c3`).

1. Release awf 0.0.2: cr-receive 0.0.1, cr-request 0.0.2, auto review without F2 (#2).

## [0.0.1] - 2026-10-18

Release tag: `v0.0.1` (`39626fcce7cadd6a77b1cf5ebc6b0ce922f37960`).

1. Add awf plugin with cr-request skill 0.0.1 (#1).

[0.0.20]: https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.20
[0.0.19]: https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.19
[0.0.18]: https://github.com/sentimony/agentic-workflow/releases/tag/v0.0.18
