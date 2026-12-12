# Changelog

## [0.0.7] - 2026-12-11

1. The default limit is ten automatic rounds per phase in place of three; a round count
   the user gave explicitly still wins.
2. A standalone invocation runs findings intake after every completed round and starts
   the next round itself when intake asks for a re-review, with or without `--auto`.
   Transitions past the review loop still await permission without `--auto`. The loop reads the budget entry of the phase of the round and passes its per-phase limit and last-round flag to `cr-received` with each request, or returns them with the evidence to the owner of an orchestrated invocation.
3. `--agent`, `--model` and `--effort` are accepted as the flag form of a reviewer
   group; `--model` without `--agent` keeps the default pair.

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
