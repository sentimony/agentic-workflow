# Verify report

The report is the answer `verify` returns. The full matrix is required before
`cr-request` and before `finalize`; a compact report is enough for an intermediate check.
Both end with the `Record:` line; the report says in words which gate is still open.

## Full report

```text
HEAD: <full SHA>   Branch: <name or detached>
Tree: <full tree ID> (committed | working - bound to no commit)
Uncommitted: <paths outside the verdict, checks run in a clean clone of HEAD, or none>
Delta: own | context from Initial dirty state | unverified
Plan: <path or none>   Spec: <path or none>   Record host: <path or none>

Claims:
C1 (AC1): <observable promise>
C2 (Task 3): <observable promise>
C3 (record): <observable promise>
C4 (R1-F2): <observable promise>
C5 (caller): <observable promise>

Matrix:
C1 | <check command> | `passed`
C2 | <check command> | `failed`
C3 | <check command> | `n/a: <reason>`
C4 | <check command> | `passed`
C5 | <check command> | `not verified: <reason>`
C6 | <check command> | `deferred to Task <n>`
C7 | <check command> | `n/a: superseded`
C8 | <check command> | `deferred to finalize`

Bar check: <weakening found, with path and line, or none; one without a ruling that breaks no claim: needs ruling: <path:line> - <what was weakened>>
Review blockers: <IDs with severity and disposition, or none>
Verdict: PASS | FAIL | INCOMPLETE (<owner> - <next action>) | BLOCKED (<what stops the check>)
Record: Verify: <verdict> full tree <tree SHA> context <digest> <YYYY-MM-DD HH:MM> [working|scoped <paths>]
```

## Compact report

```text
Verdict: <verdict>   Tree: <full tree ID>
<only rows whose status is not passed, in the matrix form>
Record: Verify: <verdict> compact tree <tree SHA> context <digest> <YYYY-MM-DD HH:MM> [working|scoped <paths>]
```

A compact `PASS` lists no rows. A scoped run ends its `Verify` line with `scoped <paths>` (the named paths, comma-separated); such a line never counts as a full `Verify: PASS` for `finalize` or `cr-request`. A compact report never stands in for the full matrix:
`finalize` and a clean `cr-request` look for a full `Verify: PASS` on the current tree.
With no record host, the `Record:` line reads `Record: none - Verify: ...` and nothing is
written.

## Claims

- Number claims `C1`, `C2`, and so on before any check runs.
- Sources, all of them when present: every `AC<n>` of the spec the plan names or the spec
  that hosts the record, every task of the plan with its `Produces` and `Covers` fields,
  the `Task`, `Ruling`, and `Deferred` lines of the record, each finding of any source review round that a
  `Received` line marks `ACCEPT` or `PARTIAL`, and the words of the caller ("fixed the
  login redirect", "all tests pass").
- The source tag in parentheses is `AC<n>`, `Task <n>`, `record`, `R<n>-F<k>` (or
  `R<n>-<reviewer>-F<k>` with several reviewers, as `cr-received` keeps it), or `caller`.
  A claim that comes from an acceptance criterion always names its `AC<n>`.
- A finding claim promises that the cited problem is gone; for `PARTIAL`, the promise is
  the remedy the `Received` and `Ruling` lines chose, not the reviewer's full suggestion.
  Its check is the command `cr-received` lists under `Checks to rerun` when that return
  block is in the conversation; a failing one points back at the finding.
- A claim is one observable promise. "Done" or "works" is split until each part has a
  check that could fail.
- A `Ruling: R<n>-F<k> superseded by <Task <n> | R<m>-F<k> | marker> - ...` line turns
  the claim of that finding into `n/a: superseded`; the `Ruling` is a claim of its own,
  checked by finding the named task in the plan, or the named finding or marker in the
  record.
- Without a plan, the sources are the spec's `AC<n>` when a spec hosts the record, the
  caller's words, and the diff from the base the caller names, or from `HEAD^` when none
  is named (from `HEAD` in a `working` run).

## Row statuses

Each status sits in a code span:

- `passed` - the check ran on the current tree and its output shows the claim holds.
- `failed` - the check ran and its output contradicts the claim.
- `n/a: <reason>` - the claim does not apply to this change, for a stated reason;
  `n/a: superseded` when a `superseded` `Ruling` covers it.
- `deferred to Task <n>` - the criterion is covered only by plan tasks with an
  `Outward: <what and where>` field, which run after a full `PASS` and a closed review
  with the user's own confirmation. The check column names that task; the row does not
  block `PASS`.
- `deferred to finalize` - the spec marks the criterion `(after finalize)`: it concerns
  state that exists only on an open PR and the branch is not pushed or has no open PR for
  this `HEAD` (a pushed `HEAD` with a PR is read from the forge by full SHA first). The row does not block `PASS` and is listed in the
  report; `finalize` checks it before it publishes or integrates and returns to `verify` when CI is red.
- `not verified: <reason>` - no check ran, or its output does not decide the claim. A
  missing tool, missing access, missing credentials, or a check outside the session's
  reach is always `not verified`, never `n/a`.

The check command is the exact command run, or the exact file and line read for a claim
that only reading can decide. "Looked fine" is not a command.

## Verdicts

- `PASS` - every row is `passed`, `n/a`, `deferred to Task <n>`, or `deferred to finalize`, the bar check found
  nothing unreported, and no review blocker is open.
- `FAIL` - at least one row is `failed`.
- `INCOMPLETE` - no row failed, but a row is `not verified`, a bar-check line `needs ruling`, or a review blocker is open.
  Name the owner (the user, `implement`, `cr-received`, CI, a named person) and the next
  action that would decide it.
- `BLOCKED` - the verification itself cannot move: the tree cannot be read, the project
  cannot be built at all, or the claims cannot be formed. Name what stops it. Two fixed
  forms: `BLOCKED (fingerprint failed: <step>)` when a recipe of
  [tree-fingerprint.md](tree-fingerprint.md) exits non-zero or prints no ID, and
  `BLOCKED (tree keeps changing: <paths or commits>)` when the fingerprint changed during a
  run and in both restarts after it (SKILL.md step 7), and
  `BLOCKED (context digest failed: <reason>)` when `scripts/context_digest.py` exits
  non-zero ([context-digest.md](context-digest.md)).

Any `not verified`, any `failed`, any weakening that `needs ruling`, or any open review blocker rules out `PASS`.

## Review blockers

Run `python3 scripts/record_gate.py --blockers <host>` ([record-gate.md](record-gate.md)):
it reads the record of the host, every round and document reviews included, and prints
each open blocker. What it leaves to this skill:

- `DEFER` closes a finding only with an owner and tracking in an issue, plan task, or
  follow-up. For GitHub findings with source threads, it also needs an open issue, reply,
  and resolve API evidence; pending or failed GitHub writes block. Local and document
  reviews retain the owner-and-tracking rule;
- `ACCEPT` and `PARTIAL` mark a finding fixed, with its claim (tag `R<n>-F<k>`) checked
  in this run over the current tree as the proof;
- when the `cr-received` return block is in the conversation, every item of its
  `Blocking:` field other than `none` is a blocker too.

Blockers come from source review rounds. Proposal findings are checked during candidate
intake and selection. Verify the actual approved task, findings or claim the selected
patch remedies. A review with an unknown tree cannot satisfy the
current-tree gate. An unfavorable review with zero findings is an evidence gap requiring
escalation, not a PASS. Whether a review of the implementation exists
(SKILL.md, "Review state and stage transitions") is different: only a `Review` line with
`mode code`, or `mode re-review` after a code review, counts, so a record with only spec
or plan reviews still lacks a code review. When the record holds the marker
`Ruling: plan revised after spec re-approval - <spec path>` or
`Ruling: spec re-approved - <YYYY-MM-DD>`, only the code reviews after the last marker
count for that question.

## Record lines

Append at the end of the plan's `## Execution record` or the spec's
`## Verification record`, inside its ```` ```text ```` block before the closing fence
when it has one; never rewrite an existing line:

```text
Verify: <verdict> <full|compact> tree <tree SHA> context <digest> <YYYY-MM-DD HH:MM> [working|scoped <paths>]
Round <loop> <n>: <cause>
Ruling: round R<n> started by the user past the limit - <user's words> - <cost if wrong>
```

`working` ends the line only for a working-tree run (SKILL.md step 1); the `finalize`
gate for `merge`, `squash`, and a ready `pr` does not accept such a verdict. The
`Ruling` line follows a `Round` line only in a run the user started past the Round rule
limit.

`<digest>` is the output of `scripts/context_digest.py` (`sha256:<64 hex>`, or `none`
with no host); `finalize` reads a line without it as `context-missing`.

`<YYYY-MM-DD HH:MM>` is the output of `date '+%Y-%m-%d %H:%M'` run right after the
re-pin (SKILL.md step 7), never a time written from memory.

For this skill `<loop>` is `verify` and the cause lists each failing claim by its source
tag and promise, for example `Round verify 2: AC3 - login redirects to /home`. `C<n>`
numbers are reassigned every run, so they never form the cause; the same tag and promise
in two rounds is the same cause for the Round rule. A `Round` line is written only when
the verdict is `FAIL` and the previous `Verify` line (the one before this run's) is not
a `FAIL` on this fingerprint and digest, a revert to an earlier tree or an edit of the plan or spec included; a repeated `FAIL` on
the same fingerprint and digest writes only a new `Verify` line, no `Round`. It is numbered one
above the last `Round verify` line in the record.

Credentials and secrets never enter a record line; use placeholder names such as
`<API_TOKEN>`.

A spec without `## Verification record` gets it as its last section on the first write:

````text
## Verification record

```text
Branch: <name>
Verify: <verdict> <full|compact> tree <tree SHA> context <digest> <YYYY-MM-DD HH:MM> [working|scoped <paths>]
```
````

The `Branch` line lets `finalize` and a later session find the record. Appending to this
section is not a material change to the spec and does not reset its approval. With no
plan and no spec, nothing is written: the `Verify:` line is printed in the report only.
