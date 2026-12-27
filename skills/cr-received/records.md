# Records, States, and the Summary

## Fields of a structured review result

- **Target reviewed** - the identity the findings belong to (step 2).
- **Axis verdicts** - `FINDINGS` and `UNASSESSED` axes are open; an `UNASSESSED` axis
  is a coverage gap to report, never a pass. The same holds for a file count that does not
  match the change (`complete: false` in `coverage.json` beside the review).
- **Findings** - become records (step 3). Confidence sets how much independent checking a
  claim needs before code changes; severity is the reviewer's label, not a fact.
- **Suggestions** - optional; they enter the fix scope only when the user asks.
- **Set aside** - each row gets a one-line ruling, kept out of scope or turned into a
  finding by evidence; the ruling goes into a `Ruling` journal line.
- **Open questions** - go to the user; never answer them with a code change.
- **Merge readiness** - an opinion; it neither blocks nor authorizes anything.

## Anchor commands

Read-only, from the worktree that will be fixed. `--no-ext-diff --no-textconv` keeps
local diff drivers from rewriting the output.

    git rev-parse --show-toplevel
    git branch --show-current
    git rev-parse HEAD
    git status --porcelain=v1 --untracked-files=all
    git diff --no-ext-diff --no-textconv --name-status <reviewed-head> HEAD
    git diff --no-ext-diff --no-textconv HEAD -- . ':(exclude)<host-path>' | git hash-object --stdin
    git ls-files --others --exclude-standard -- . ':(exclude)<host-path>' | git hash-object --stdin-paths

`<host-path>` is the record host relative to the root; drop the `-- . ':(exclude)...'`
part when there is no host in the repository. Leaving the host out keeps the record lines
that the review step appends after a review from changing the uncommitted state. The last two
commands are the `Uncommitted state` recipe of the review target definition, word
for word, so the two values compare. `--stdin-paths` unquotes the C-quoted names that
`ls-files` prints under `core.quotePath`, so untracked names with non-ASCII bytes, quotes,
tabs, or newlines hash as they are. The last two commands serve an uncommitted boundary only: for a
committed-tree target `Uncommitted state` is `none`, and another session's edits, staged or not, and
tracked paths the index dropped stay outside the identity.
The tree fingerprint comes from the `## Committed tree` recipe in
[tree-fingerprint.md](tree-fingerprint.md).

## Identity record

    Reviewed head: <full SHA from the review, or unknown>
    Base: <base ref and SHA, or unknown>
    Included paths: <paths or whole tree>
    Uncommitted state: <diff hash and untracked file hashes without the host, or none>
    Tree: <fingerprint>

Keep one record for the reviewed target (`Tree` from the review when it states one) and
one for the current tree. The current tree matches the reviewed target when HEAD, the
base, the included paths, the uncommitted state, and `Tree` all match. For a committed-tree
target another session's edits to tracked files are foreign changes outside the identity (review
target definition, "Others' changes"): they stay out of `Uncommitted state`, and only an edit to a path a finding cites
needs a recheck, made against the committed version of that path (`git show HEAD:<path>`), never against
the foreign local edit. Any
difference moves the affected findings to a recheck against current code. Every
disposition is bound to the current `Tree`: after any edit, earlier decisions on other
records stand only once rechecked against the new fingerprint.

## External identity and automatic budget

For a bounded host REJECT reply, use the helper and conflict handling in
[return.md](return.md); a conflict leaves the new disposition unsynchronized.

Map `(repository, PR, origin_review_id, original_id)` and reviewed SHA to a local
`R<n>-F<k>` in an append-only `Ruling`; preserve prior IDs even when source rounds
collide. Import missing `Review` and `Finding` lines before `Received`, once per source.
A `Ruling: review R<n> origin <automatic|user-started|external> - <source and
authorization>` identifies how the review began. Count distinct automatic origins, not
local round numbers or external review counts. Reconstruct missing provenance from
evidence; if unknown, escalate rather than assume a fresh budget.

## Finding record

    ID: <R<n>-F<k>, R<n>-<reviewer>-F<k>, the reviewer's own, or F1, F2, ...>
    Source: <reviewer or tool, and where the item lives>
    Reviewer wording: <verbatim>
    Reviewer severity and confidence: <as labelled, or missing>
    Claim: <the smallest precise statement of the alleged problem>
    Location: <current file, symbol, or boundary>
    Assessment: <state>
    Evidence: <what was checked and what it showed>
    Actual impact: <judged from the code>
    Disposition: <ACCEPT | PARTIAL | REJECT | DEFER | ESCALATE>
    Rationale: <why this disposition, and why the remedy differs if PARTIAL>
    Related: <primary record, dependents>
    Resolution evidence: <check, result, why it proves the finding>

## Assessment states

- `OPEN` - not checked yet; never the final state of a material record.
- `CONFIRMED` - reachable and has the stated impact on the current tree.
- `NARROWER` - real, but narrower, different, or less severe than claimed.
- `UNFOUNDED` - not reachable, contradicted by evidence, or based on a wrong premise.
- `OUTDATED` - may have held for the reviewed revision but not for the current tree.
- `SAME CAUSE` - the same root cause as a named primary record.
- `NEEDS RULING` - cannot be settled without information or a ruling the user holds.

Assessment and disposition are separate: a `CONFIRMED` finding can be `DEFER`, and a
`NARROWER` one can be `ACCEPT` once rescoped.

## Dispositions

- `ACCEPT` - valid; fix now.
- `PARTIAL` - the concern is valid, the suggested remedy is not; fix it your way and say
  why.
- `REJECT` - invalid, stale, or covered by another record, with the evidence.
- `DEFER` - valid and non-blocking, with an owner and a place to track it; never for a
  blocker.
- `ESCALATE` - needs a decision the user or another owner makes: product scope,
  architecture, security posture, a public contract, or a conflict with an earlier user
  decision. It stays open across rounds until a `Ruling: R<n>-F<k> escalation decided`
  line; records that do not depend on it are fixed in the same pass.

## Evidence for findings on a spec or plan

A document finding cites a section (`§<heading>`) and has no test to fail. Use one of:

- a one-off reproduction: run the command, read the file, or query the repository the
  section relies on, and record what it showed;
- a pointer to coverage elsewhere: the plan step or task that already handles the point
  (for example, deferred to `Task <n>`), quoted by heading;
- a scoped re-review: after the edit, only the changed section goes back to a review
  in document mode, not the whole file.

The resolution evidence of a document fix is the edited section and the file's new
`sha256`.

## Summary

    Reviewed target: <identity>
    Current tree: <identity; drift and its effect>
    Uncovered axes: <UNASSESSED axes and why>

    ACCEPT n | PARTIAL n | REJECT n | DEFER n | ESCALATE n

    Resolved:  <ID - change - evidence>
    Rejected:  <ID - assessment - evidence>
    Deferred:  <ID - owner - where tracked>
    Set aside: <row - ruling>
    Escalated: <ID - decision needed - options; open ones from earlier rounds too>
    Open questions: <from the review and from verification>
    Checks run: <commands, results, and the class of each failure>
    Re-review: <needed for which scope, or not needed - reason>

Report counts as they are; a rejected or deferred finding is a result, not a failure to
hide.
