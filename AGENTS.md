# AGENTS.md

## Layout

- `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.antigravity-plugin/plugin.json` - the three manifests with identical `name` and `version`; there is no root `plugin.json`. Only the Codex manifest carries `skills: "./skills/"` and `interface`; the Antigravity one carries `$schema`, `displayName`, `suggestedPrompts`, and `category`.
- `skills/<skill>/` - `SKILL.md`, `CHANGELOG.md`, `LICENSE`, reference files next to `SKILL.md`.
- `.github/workflows/ci.yml` - metadata, manifests, Unicode, and review-helper validation.
  The caller delegates to
  `sentimony/github-workflows/.github/workflows/shared-auto-reviewer.yaml`
  using the `validate` CI job adapter. The caller pins the full SHA of a commit in `main`
  of `sentimony/github-workflows` with the version in a comment (`@<sha> # vX.Y.Z`); the pin
  lives only in the caller's `uses:` line.
  The shared workflow owns the engine and its tests;
  local `scripts/test_auto_reviewer.py` checks the caller contract. Run it with
  `python3 -m unittest discover -s scripts -p 'test_auto_reviewer.py'`.

  Repository variables configure the review: `CLAUDE_REVIEW_MODEL` defaults to
  `claude-sonnet-5-5`, `CLAUDE_REVIEW_EFFORT` to `medium`, and
  `CLAUDE_REVIEW_MAX_ROUNDS` to 10 when empty. Invalid values fail before inference.
  `REVIEW_SKILLS_REF` can pin a full SHA instead of the latest released `cr-request`.
  One `auto-review-rounds-N` label overrides the configured round limit; malformed or
  multiple labels fail validation. An explicit yngwald request or dispatch bypasses the
  count while retaining the other guards. The count includes manual reviews. CI
  eligibility uses a successful push or workflow_dispatch run on the full head SHA.
  Automatic triggers start the first review of an eligible PR; repeats require a new
  head and new or unresolved prior Critical or Important findings. The shared schema
  and transport retain compatibility with older released
  skills; changing the pin does not bypass the compatibility check.

## Rules

- New skill: place it in root `skills/`; frontmatter `name` equals the directory.
  The three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`) must keep equal `name` and `version`; `scripts/check_plugin_layout.py` enforces it and rejects a root `plugin.json`.
- Versions: patch bumps; manifest `version` equals the release tag without `v`; the top
  `CHANGELOG.md` entry matches `metadata.version`. README shows the repository
  version, each plugin version, and each skill version.
- No marketplace of its own: the `agentflow` entry lives in sentimony/marketplace (both
  `marketplace.json` files), and CI fails if `.claude-plugin/marketplace.json` or
  `.agents/plugins/marketplace.json` comes back. After a release tag, bump that entry's `ref`
  with a sentimony/marketplace patch release.
- Releases go through the `rc-verifier` and `releaser` roles (contracts and the release
  checklist in the `skills-aiassist` workbench): `rc-verifier` approves the tree, then
  `releaser` commits, squash-merges the PR, and pushes the annotated tag.
- `auto-reviewer.yaml` changes in a PR reach `workflow_run` only after merge (it uses the default
  branch copy); `pull_request` runs use the PR branch copy. `.auto-reviewer/` is reserved for the
  review job and must not be tracked.
  To test a changed workflow on its own PR, push, wait for green CI, then open the PR or request
  yngwald: on the first head the `main` copy's `workflow_run` shares the review job's per-PR
  group and can cancel the PR copy's review. The `workflow_run` run carries the `main` head SHA,
  not the PR head: wait for `gh run list --commit <full head SHA> --workflow CI` and then for
  `gh run list --event workflow_run --limit 1` to complete before requesting yngwald. The
  `/cr-request` version in the review footer shows which workflow copy posted it.
- The shared workflow keeps one run per head SHA (workflow-level concurrency), so automatic
  runs for one head no longer race, and a late CI run for an older head cannot cancel the review
  of a newer one; the review job's per-PR group lets a newer head's review cancel an older one,
  which publish reports as superseded. A `workflow_dispatch` run and an event-driven run for the
  same head meet only in that job group, so one review cancels the other and the head can end
  with an `error` status and no review: an accepted trade-off, not a defect for review;
  re-requesting yngwald recovers, and the status is advisory.
- A review run that fails with `is_error: true` after a few turns and the log line "You've hit
  your session limit · resets <time>" hit the OAuth usage limit: re-request yngwald after that
  time instead of changing the workflow.
- The CI-review draft contract, including its closing lines, belongs to the shared Auto Reviewer
  (`sentimony/github-workflows`); plugin skills do not print a `Next step` line.
  The shared repository tests the engine, including footer grammar, gates, ledgers,
  recovery, and merged summaries. Local tests check the caller contract.
  CI validates both review helpers:

  1. `python3 -m unittest discover -s skills/cr-received/scripts -p 'test_*.py'`
  2. `python3 -m unittest discover -s skills/cr-request/scripts -p 'test_*.py'`

  Paired owner/core tests require an explicit `LAUNCHER_TEST_ENTRY` (path to the launcher script file); without one
  CI reports that case skipped and makes no compatibility-pair claim.
- The reviewer writes `review-actions.json` without a write PAT. Trusted publish
  validates its schema, identities, current PR head, and yngwald token ownership, then
  persists a `claude-review-ledger:v1` envelope in the review body with PUT/GET readback
  before actions. Review artifacts are temporary transport; the ledger is the durable
  source. Publishing reviews/replies needs Pull requests RW; accepted defer issues need
  Issues RW on the selected repository and organization approval. The yngwald PAT and
  its rights stay unchanged; yngwald authors reviews, issues, replies, ledgers, and
  merged summaries. Only the API-only `resolve_threads` job gets `contents: write` and
  `pull-requests: write` on GITHUB_TOKEN, which expires with the job; it resolves as
  `github-actions[bot]`. This is an accepted trade-off, not a defect for review: a
  long-lived Contents-write PAT would risk pushes to main. The job still has
  content-write power during its lifetime, so it has no PAT, checkout, PR code,
  artifacts, or model-output parser. It obtains thread IDs from GitHub metadata after
  checking the current PR/head/review and origin/root; accepted defer also requires
  fresh open-issue and root-bound reply metadata. Publish and completion keep
  `pull-requests: read`, `statuses: write` on GITHUB_TOKEN. Completion independently
  reads canonical, issue, reply, and thread evidence from the API before recording
  success. Resolve readback accepts earlier actors too, without a
  `resolvedBy == yngwald` requirement; source review, issue, and reply authors stay
  yngwald. Do not infer write access from a successful metadata GET or widen token
  rights automatically. Deferred work counts as complete only after issue, reply, and
  resolve readback; retries recover recorded progress instead of duplicating writes. The
  host's bounded REJECT helper reuses an identical disposition marker and stops on a
  changed marker for an owner ruling.
- REJECT and fully confirmed accepted deferrals stop blocking automatic rounds. Accepted
  deferrals are bound to the snapshot prepared before inference; a proposal changed after that
  snapshot stops the action. The publish finalizer ends only its own pending status after a
  failure and leaves a newer run's status alone.
- The merged-only summary reads GitHub history without checkout or inference, validates
  yngwald ledgers and source markers, and updates one own summary comment. REJECT counts
  rejected findings; DECLINED defer does not. Later structured evidence determines each
  finding's bucket; missing legacy evidence or duration stays unknown. Closed unmerged PRs
  and PRs without yngwald reviews produce no summary. Its concurrency is separate from review.
1. A hostless ready PR requires fresh project checks on its current committed target,
   with commands/results in the report and PR body; undefined or unavailable checks
   require draft/clarification. Ready uses fresh local verification; remote jobs may
   start after ready. Unknown merge policy remains unknown, and merge still requires
   every applicable check. No tracked host is created solely for this gate.
   This supersedes the old exemption for ready PRs only. Other hostless integration
   semantics remain an accepted trade-off, not a defect for review, because the
   approved delivery scope revises ready verification without redesigning those routes.
2. Delivery contracts live in `skills/finalize/squash.md`,
   `skills/implement/post-merge.md` and
   `skills/finalize/cleanup.md`. Read the applicable contract before ready,
   merge, post-merge evidence or cleanup. Canonical completion uses an authorized own
   PR comment with readback; unavailable publication remains evidence-pending in a
   private store under `~/.sentimony`. Post-merge tasks leave tracked plan/spec files on the base
   unchanged. `PendingStore` checks paths before use rather than through directory descriptors; a
   same-user process could swap a component in between. This is an accepted trade-off, not a defect
   for review: the store is a private 0700 directory outside the project, one trusted host
   serializes it, and a `dir_fd` redesign risks the evidence flow.
   Removing transferred duplicate hunks requires the captured ownership journal and
   canonical evidence. Branch/workspace disposal is separate: require current user
   authority, current branch/workspace integration or retention and data guards, plus
   an explicit trusted inventory of post-merge tasks. An explicit no-task inventory
   makes evidence not applicable; committed-only/local merges need no fabricated
   patch, PR or deployment. Unknown inventory or actual tasks with pending evidence
   block disposal. Preserve foreign staging and all local data; auto supplies no force.
   The helper conservatively blocks whole-clone removal when its common Git storage
   is inside the removal root. Linked-worktree removal requires proof that common Git
   storage and retaining refs survive outside that root; a local ref alone is no proof.
3. After delivery changes run the nonempty suites in CI's `Test delivery helpers`:
   `python3 -m unittest discover -s skills/verify/scripts -p test_dependency_isolation.py`,
   `python3 -m unittest discover -s skills/finalize/scripts -p test_delivery_gate.py`,
   `python3 -m unittest discover -s skills/finalize/scripts -p test_cleanup_guard.py`,
   `python3 -m unittest discover -s skills/implement/scripts -p test_post_merge_evidence.py`,
   and `python3 -m unittest discover -s scripts -p test_delivery_integration.py`.
   The actual CI step rejects zero discovered tests for each suite. Offline fixtures
   do not prove production adapters, live forge actions, deployment or native evals.
- `finalize` advises `pr --draft` for a `working` verdict although a draft carries only
  committed work: the uncommitted paths are listed as not integrated, and committing them is
  the user's call under the commit policy. This is an accepted trade-off, not a defect for
  review.
- Renaming a released skill moves `skills/<old>/` to `skills/<new>/` like a directory rename:
  no file of the old skill remains. Its files change only in the name and its mentions; the
  version continues with a patch bump, and the CHANGELOG entry names the old name. The old
  name goes to the last `Deprecated` group of `skills.sh.json`. Content changes go in a separate PR and version.
- `skills.sh.json` lists every skill skills.sh knows for this repository: a name missing
  from it shows on the skills.sh page under an unwanted `Other skills` heading. Any change
  that adds, renames, moves out or removes a skill updates the file in the same PR. A skill
  under `skills/` goes to the `Skills` group, both its `skills` list and the parentheses of
  its description, in README order. A name with no files left goes to the last `Deprecated`
  group, and that group's description records it in two pairs of parentheses, entries
  separated by ` · `: renamed skills as `old → new` (`cr-receive → cr-received`), skills
  moved to another repository as `skill → owner/repo` (`cross-cr → sentimony/cross-agent ·
  session-learnings → sentimony/skills`).
1. `resolve-issue` owns issue orchestration. Stage skills remain usable standalone.
   Without auto, finish a meaningful stage and ask for the next transition. With auto,
   continue within current verified authority and pass the flag to every invoked skill.
   An orchestrated stage returns evidence/next action to its owner rather than launching
   another stage itself. Historical mode never restores permission in a new session.
   Critical product decisions, Round rule, quality gates and explicit bans remain.
   Configured delivery uses the installed G3 host bridge, fresh action authority and
   verified project contracts; unknown contracts block their actions. Native/full
   production acceptance remains unverified by synthetic tests. The installed review
   adapter remains owner of review policy; ordinary consultations use the generic core.
- A skill description is a minimal thesis followed by `Use when ...`, without `You MUST`; all
  agentflow skills follow this shape.
- Skills of this plugin name no skill of another plugin, and `cr-request` and `cr-received` name
  no other skill at all; `scripts/check_skill_refs.py` enforces it in CI. The stage order lives
  in the `agentic-workflow` skill. The foreign names come from the committed snapshot
  `scripts/foreign-skills.json`; refresh it with `python3 scripts/check_skill_refs.py --update-snapshot`
  and commit it when the CI step that compares it with the live `main` of both repositories warns.
1. The installed owner adapter (two identical copies, `scripts/test_adapter_copies.py`) reads its own
   `brief.md` and `lenses.md` headings. Keep Reviewer instructions, Result contract, Severity, Intent, System
   and Craft stable; after edits run the owner adapter fixture suite. The host-only
   closing-line rules after the Not checkable paragraph stay outside reviewer context.
2. A delegated CLI reviewer and same-host subagent can read local review archives
   despite snapshot exclusion: an accepted trade-off, not a defect for review,
   because stronger OS containment remains a separate design.

1. Generic cr-request review output belongs to the skill. Auto Reviewer presentation,
  footer validation, transport, and their fixtures belong to `sentimony/github-workflows`;
  preserve compatibility with the generic review result when changing either contract.
- A review fix that rewords a skill's `SKILL.md` also updates the same wording in that skill's
  unreleased top `CHANGELOG.md` entry, in the same commit.
- A plan or spec that improves one of this repository's skills contains a `skill-tuning`
  task for that skill: it checks the frontmatter and the body length, and compares a changed
  `description` before and after and against trigger cases. A `description` that grew in the
  plan is a review finding, not a minor point.
- License: MIT, Ihor Orlovskyi.
- Branches are squash-merged into `main` via PR.
- The signs §1-§9 are permanent identifiers of the rules, not their order in this document. §4 covers
  only the local checkout and branch: the limits on commits, pushes and tags hold after a squash too.
- The skills in `skills/` are written for any project; in this repository §3 and §4 combine with them
  like this:
  - §3 sets the branch and the worktree of a task and wins over a skill's default: do not work in place
    in the main checkout (`skills/implement/isolation.md`), and after the merge
    (`skills/finalize/squash.md`) put the task's worktree on
    `git switch --detach refs/remotes/origin/main` instead of `main` and update the main checkout only
    when it has no uncommitted changes.
  - Worktrees inside a task are its parts, not new tasks: the branch of a parallel subagent starts from
    the controller's branch, and temporary detached worktrees stay as the skills describe them.
  - Clean up by §4 only when the disposal conditions of `skills/finalize/cleanup.md` are met too.
- §2 In replies to the user, give every mention of an issue, pull request or merge request as a
  Markdown link to it (`[#247](https://github.com/<owner>/<repo>/pull/247)`, from another
  repository `[<owner>/<repo>#66](...)`), in lists and tables too: the Claude Code terminal
  makes a link clickable, and a bare number is not.
- §3 One task, one worktree: make a new branch only together with its worktree from the fresh
  `origin/main` (`git fetch origin`, then
  `git worktree add --no-track -b <branch> <path> refs/remotes/origin/main`). The main checkout (the
  first path of `git worktree list`) always stays on the fresh `main`: make no branch and do no task
  in it. Update it (`git merge --ff-only refs/remotes/origin/main`) only when it has no uncommitted
  changes. Do not switch a worktree to `main`: a branch checked out in a worktree blocks
  `git switch main` in the main checkout.
- §4 After a squash merge bring the main checkout to the fresh `main` (`git fetch origin`, on another
  branch also `git switch main`, then `git merge --ff-only refs/remotes/origin/main`), remove the
  worktree of the merged branch (`git worktree remove <path>`; it deletes the ignored files in it
  without a message: first copy to the main checkout those whose content no command can bring back (a
  filled `.env/` file, say), overwrite nothing there, and when a file there differs or a copy fails,
  keep the worktree and report it) and delete the merged local branch with `git branch -D <branch>`: Git
  does not see a squashed branch as merged, so `git branch -d` may refuse it. Leave a main checkout with
  uncommitted changes, or on the branch of another open PR, as it is and report it. Remove the worktree
  and the branch only when both checks hold: `git rev-parse --verify refs/heads/<branch>` prints the
  merged head of the PR (`gh pr view <n> --json headRefOid`), and merging the branch into `origin/main`
  would change nothing: `git merge-tree --write-tree refs/remotes/origin/main refs/heads/<branch>`
  succeeds and prints the same tree as `git rev-parse --verify "refs/remotes/origin/main^{tree}"`. On an
  error or a difference keep both and tell the user which check failed.
- §6 Name a new branch `YYMMDDtHHMM-dev-session` by the current local date and time (a lowercase `t`,
  `date +%y%m%dt%H%M`), without a topic or a version number.
- §7 Uncommitted changes you did not make (the user's or another session's) are valid: work on top of
  them, do not revert them, and do not include them in your commits unless asked.
- §8 The user's personal preferences are in the gitignored `AGENTS.local.md` beside this file: when it
  exists, read it before the first reply. In a worktree without it, read the one in the main checkout
  (the first path of `git worktree list`). Where the two files disagree, this one wins.
  @AGENTS.local.md
- §9 Before a commit, merge or PR open the skill `git-gotchas`; before a shell script or a scripted text
  edit, `shell-gotchas`; before running a subagent or an agent CLI, and before writing a brief for one,
  `agent-cli-gotchas`; before editing a workflow, `actions-gotchas`. When the one you need is not
  installed, name it in one line of the final reply and go on without it.
- English only, plain hyphen.

## ADR

1. Before an architectural change, read relevant current decisions (`docs/adr`), the [ADR policy](docs/adr-adoption/policy.md), and [template](docs/adr-adoption/templates/adr.md); show conflicts to the owner and record important approved choices under that policy.
