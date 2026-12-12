# Changelog

## [0.0.4] - 2026-12-11

1. Index the standalone external review loop: intake and repeat rounds run without waiting, up to ten automatic rounds per phase; an orchestrated invocation keeps its owner's limit. The transition table sends a completed round to `cr-received` only for an orchestrated invocation.

## [0.0.3] - 2026-12-08

1. Index external review as a selected alternative and proposal comparison as an optional fix path with decision-only intake.

## [0.0.2] - 2026-12-02

1. The `description` is quoted: the unquoted value held `: ` inside a plain scalar, so the frontmatter was invalid YAML and a host could skip the skill. The text is unchanged.

## [0.0.1] - 2026-12-02

1. First version: an index of the agentflow chain with a transition table that replaces the `Next step` lines of the stage skills. Rows of one skill are ordered with stop rows and gates before the rows that move on (the round rule before FAIL in `verify`, post-merge evidence pending first in `implement` and `finalize`, the round rule, an unfavorable verdict without findings and an unsaved review archive first in `cr-request`, a pending cleanup confirmation or decision before the learnings row in `finalize`, and stop rows for `REVIEWER UNAVAILABLE` in `cr-received`, a stopped intake in `resolve-pr` and nothing to run in `resume-task`).
2. Maps the `Route` types of `cr-received` (`verification`, `spec change`, `plan change`) to the skills that handle them.
