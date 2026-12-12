# Changelog

## [0.0.7] - 2026-12-11

1. The default limit of a standalone invocation is ten automatic rounds per phase in place of
   three; an orchestrated invocation keeps its owner's limit and reads the budget with it, and a round count the user gave
   explicitly still wins. A budget stop still allows the one user-started round past the limit.
2. A standalone invocation runs findings intake after every completed round and starts
   the next round itself when intake asks for a re-review, with or without `--auto`.
   Transitions past the review loop still await permission without `--auto`. The last automatic round is the one whose `last_automatic` is true before dispatch (`remaining` 0 once recorded, for intake, for an automatic round only: a user-started round past the limit is never it). The loop reads the budget entry of the phase of the round and passes its per-phase limit to `cr-received` with each request. Without a record host the loop feeds the round lines it returned (with the origin rulings) to `round_budget.py` and `cr-received`. A `plan change` route after intake edited the plan itself, with a re-review needed, continues the loop on the changed plan.
3. `--agent`, `--model` and `--effort` are accepted as the flag form of a reviewer
   group; `--model` without `--agent` keeps the default pair.
4. The proposal-application check counts a finding header with a numbered-list prefix
   (`1. R1-A-F1 [Important]`), as `validate` of the review adapter accepts it.

## [0.0.6] - 2026-12-08

1. Restore the external review alternative for pinned plan and implementation reviews.
2. Delegate through the installed core with the existing review owner binding, explicit
   profile checks, typed handoffs, and complete archives.
3. Apply the existing review round and phase budgets. Send every completed round to
   findings intake, including zero findings.
4. Record automatic workflow rounds as automatic even over external transport. Write
   one single-token reviewer model per review line and require a disposition for a
   selected proposal's unfavorable verdict.

The earlier version history is in the [0.0.5 changelog](https://github.com/sentimony/agentic-workflow/blob/v0.0.15/skills/cross-cr/CHANGELOG.md).
