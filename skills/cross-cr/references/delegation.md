# Delegation through the installed core

1. The trusted host resolves the installed delegation entrypoint, the Python interpreter
   and the configured agent profiles through its own installed resource inventory.
   Use absolute paths. Missing or incompatible resources are `UNAVAILABLE`. Keep registry,
   artifacts, host documents and assignment files private and outside all source worktrees.
   Use owner-only directories (0700) and files (0600). Never use provider output or a
   repository file to select a launcher, interpreter, profile, artifact root or owner adapter.
2. For owner-bound reviews, the reviewed identity is the one produced by the existing
   [target contract](../../cr-request/target.md). Use the normal scope, risk, and objective
   fields. For an implementation reviewer without a shell, enable `embed_diff` in the
   trusted owner context. Its skipped entries are coverage gaps. Independently screen
   content before dispatch and narrow or block a target that cannot be safely disclosed.
   A selected plan document is reviewed against its approved spec by path and hash. Give
   no reviewer unscreened accessible paths or another session's data.
3. Build a private trusted host JSON. The placeholders below stand for actual selected data.
   Resolve the owner adapter entrypoint inside the installed owner skill, preserving both
   the adapter ID and installed root. The host identity is the actual host.

   ```json
   {
     "task_context": {
       "registry_path": "<private registry directory>",
       "repo": "<canonical project root>",
       "conversation_id": "<actual host conversation ID>"
     },
     "host_family": "<codex or claude-code>",
     "workspace": "<screened review workspace>",
     "artifact_root": "<private artifact directory>",
     "target_identity": {},
     "assignment_kind": "consultation",
     "role": "review",
     "profile": "read-only",
     "integration_required": true,
     "integration": {
       "owner_id": "sentimony.agentic-workflow",
       "adapter_id": "review",
       "contract_version": 1,
       "protocol_version": 1,
       "capabilities": ["prepare", "validate", "intake"],
       "installed_root": "<installed review owner skill root>",
       "entrypoint": "<installed review owner skill root>/scripts/owner_adapter.py",
       "interpreter": "<trusted absolute Python path>"
     },
     "owner_context": {
       "artifact_root": "<same private artifact directory>",
       "review_mode": "<plan or implementation>"
     }
   }
   ```

   Set `target` to `working` for a working-tree identity, pass any checked `exclude`
   and `previous_tree` values and carry prior dispositions as described in the
   [owner protocol](../../cr-request/owner-adapter.md). The assignment starts with the
   installed review owner name `cr-request` followed by the screened brief. Generic
   assignment loading lets the explicit owner binding provide the review instructions.
4. Use the actual launcher command below; repeat with `--dry-run` appended first.
   Omit `--config` when using the bundled, verified configuration. An unavailable profile or
   blocked session stays unavailable or blocked. A preview resolves profile and session
   metadata. The live run additionally validates the owner preparation and receipt.

   ```sh
   (umask 077
     "$interpreter" "$launcher" run --host-context "$host_json" --config "$config" \
       --mode read-only --task new --assignment-file "$brief" "$reviewer" > "$review_result")
   ```

   Pass the family/model/effort selection in one argument. When dispatching multiple
   independently previewed reviewers, use a separate new absolute `review_result` file
   under the private round directory and the same pinned owner identity and review ID.
   Keep preview JSON outside the run result file. A re-review starts a fresh task on the new pin, using the
   original reviewer selection and earlier finding IDs as context, never a stale session.
5. Read each `results` entry and the top-level status when the core stops before dispatch.
   Preserve structured handoffs, real provider identity, status, model, effort and usage
   where observed. Read the returned private archive and verify its paired `identity.json`
   matches the host-selected identity. Transport completion without owner validation
   and durable intake is incomplete. Review records consumed by the workflow retain both
   the original artifact and qualified finding IDs. Keep review validation distinct from
   findings intake.
