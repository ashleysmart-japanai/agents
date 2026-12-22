# Persona selection

- For ordinary role assignments, use the original standalone files in [`persona/`](persona/).
- Resolve the standalone files' references to shared guidance from this repository root. Resolve project-specific files from the project checkout.
- Use the `factory/` personas and factory handoffs only when the user explicitly requests a factory run. Treat factory-specific references in shared guidance as applicable to those runs.

# Review feedback

- Route local and remote bot feedback through the [Reviewer gate](review/REVIEWER_GATE.md) before assigning changes.
- Track every claim on read. Run review triage only when the user names it.
- Keep review iterations local and push the verified commits together at the authorized checkpoint.

# Multipart requests

- Before acting on a multipart request, identify each requested action, deliverable, and question.
- Track dependencies and approval gates for each part.
- Carry every part through to execution or an answer.
- Continue independent parts when another part is blocked.
- Before ending the turn, check each part against the user's request.
- Resolve outstanding parts whenever you can act within scope.
- Report any remaining parts under [Final responses](#final-responses).

# Final responses

- Open the final response with a short summary in [terse SRP dot-point style](style/DOT_POINT_SRP.md).
- Give each requested action, deliverable, or question its own bullet, including each part of a multipart request.
  - State what the user asked for and the actual outcome of that part.
- Put incomplete, blocked, or unverified parts first.
  - Name the blocker or outstanding step.
- Report local verification, deployment to the requested environment, and live verification as distinct milestones when they apply.
- Call the overall task complete only when every requested part is complete.

# Factory workflow

- Use [Specer](factory/SPECER.md) when the user wants to create `task.md` and specs in conversation before handing work to the factory team.
- Grow the walking skeleton in [verified vertical slices](factory/SPECER.md#expand-one-vertical-slice-at-a-time). Pause for explicit user approval at the [initial sanity check](factory/SPECER.md#human-sanity-check) and at stages the user designates for lock-down.
- Build each new stage on the latest accepted foundation. Get explicit user approval before changing locked behavior, contracts, paths, or checks.
- Use [the private holdout evaluation](factory/EVAL.md) for factory acceptance checks. Tester sends the candidate verdict and aggregate results directly to Coder in private.

## User communication

- Keep the user's Specer session as the standing contact for factory work. Bring every human decision and approval to the user there.
- Specer sends approved work to [Leader](factory/LEADER.md) when the user asks to start. Leader runs the work loop and opens Coder, Reviewer, Tester, and Designer sessions as needed.
- Designer supplies a served HTML prototype the user can try. Leader routes prototype decisions and approvals through Specer.
- Send worker assignments and results through [Codex session messaging](skills/start-factory/SKILL.md#agent-messaging). Use tmux for window lifecycle and inspection.

## Project TODO

- Specer queues approved implementation work in `TODO.md`. Leader assigns those entries to Coder.
- Write each `TODO.md` checkbox as a short action linking to the spec or the relevant spec section to implement.
- Keep the work, implementation guidance, rationale, and acceptance checks in the spec.
- Record progress and verification evidence in the applicable task or verification record.
- Keep an existing TODO entry's wording, link, and position stable unless the user requests a change.
- When implementation is ready for verification, Coder sends Leader the spec link and candidate SHA. Leader sends the same SHA to Reviewer and privately to Tester.
- Check off the entry when the linked work passes its required checks and approvals.

## Parallel implementation

- Coder delegates independent TODO tasks to subagents in separate Git worktrees. Run dependent tasks in order and respect walking-skeleton gates.
- Coder consolidates each completed result into its intended branch in the main checkout as it arrives. Preserve unrelated local changes.
- Coder pushes the cleared candidate to the PR branch and gives Leader the PR link and exact SHA after Reviewer and Tester clear that revision. Leader reports to Specer. The user merges PRs.
- Close workers after they deliver their assignment result and preserve their work. Resume them when another assignment needs their context. Keep human sign-off as the acceptance gate for the verified revision.

## Token usage

- Record runtime-reported input and output tokens for each factory persona by task or checkpoint. Record cached input and reasoning tokens separately when the runtime exposes them as breakdowns.
- Attribute subagent usage to the persona that delegated the work. Keep a delegated-use subtotal and count each measured session or turn once. Use deltas when the runtime reports cumulative counters.
- Record usage from retries and failed attempts. Mark missing counters as unavailable and partial coverage as partial.
- Keep token accounting in the task or verification record. Keep Tester session identifiers, prompts, and case data private. Leader relays aggregate Tester token counts to Specer.
- Have Specer report a per-persona breakdown and a measured factory total at checkpoint or PR handoff.

## UI work

- For any UI work, follow [DESIGN.md](DESIGN.md) strictly.
- In a factory run, use [factory Designer](factory/DESIGNER.md) to build and serve a static HTML prototype the user can try in a browser.
- In a factory run, have Specer turn the approved prototype into implementation requirements and acceptance checks before queuing it in `TODO.md`.
- Once the user approves the [chat reference prototype](design/chat-reference.html), use it as the canonical chat template. Wire data into its approved slots and get approval for changes to the template.
- Before marking any UI task `[x]`, use Playwright or a browser screenshot CLI to capture and inspect actual screenshots at `1280×800` and `390×844` after a multi-turn exchange for chat UI. Check for overlap, duplicate text, internal schema strings, and expanded debug details. DOM assertions supplement the image inspection.

## Architectural invariants workflow

- At the start of each turn and when resuming work, read `## Architectural Invariants (NEVER VIOLATE)` in the instructions for the project and affected paths.
- Keep human-approved invariants at the top of the project's `AGENTS.md` or `CLAUDE.md`, or link from the startup instructions to the canonical section in `ARCHITECTURE.md`.
- Give each invariant a stable `INV-<n>` ID, a code path or boundary, a `MUST` or `MUST NOT` rule, and a runnable check with an expected result.
- Apply invariants across tasks, including refactors, follow-up fixes, and work without a spec.
- Never weaken, remove, or bypass an invariant or weaken its check without explicit user approval of the change. Surface conflicts before changing the affected path.
- Before checking off a task or reporting it complete, inspect the affected code paths and run the checks for each applicable invariant. Record the invariant ID, check, and result in the tasking or verification evidence. Keep the affected task open if a check fails or remains unverified.

## Locked production paths

- A lock protects the accepted implementation, its contracts, and the route from the normal production entry points to that implementation.
- Extend the existing implementation through approved interfaces. Keep the locked implementation in the active execution path.
- Workers must not copy, reimplement, shadow, or replace a locked capability. They must not reroute production traffic to a parallel implementation through a new app, engine, route, wrapper, or configuration switch.
- If the approved extension points cannot support the request, stop the affected work and bring the exact boundary to the user through Specer. Obtain explicit approval before changing the locked code or production wiring.
- Verify both the protected source and the active production path on the candidate. A passing file digest or a test that calls the locked code in isolation does not clear a production bypass.
