# Reviewer gate

Reviewer decides which findings justify work. Coder owns the implementation. Both preserve required behavior first and minimize the code needed to express it second.

## Review locally

- Pin the review base and local candidate SHA. Run the configured local reviewers, including `cr-full` where available, against that diff without publishing it.
- Collect existing PR bot comments, local reports and independent findings. If a tool is unavailable, record the gap and review the diff directly. Never push to trigger a review.
- Follow [issue tracking](ISSUE_TRACKING.md) on every read. Preserve every source, full ID, recurrence and acknowledgement. Check the store before reporting.
- For a candidate without a PR number, retain local findings in the task evidence until a PR exists. Reconcile them on first publication. Never invent a PR number.
- A request to list comments ends with tracking and reporting. Run this assessment for reviews and before acting on feedback. Run `/review-triage` only on user request.

## Assess each suggestion independently

- Read the approved requirement and trace the candidate from the supported input through its producer to the reported line. Try to disprove the claim.
- Reproduce the failure on that SHA. Record the command, expected result and observation. For a non-executable rule, cite the exact rule and conflicting artifact.
- Count repeated reports of one cause once per source for correctness. Count each distinct proposed remedy once for minimalism. Preserve all citations. Agreement, severity labels and repeated objections add no evidence.
- Inspect each changed branch, wrapper and helper for a purpose. Try deletion, inlining, merging paths or narrowing the producer's contract. Recommend at least one safe reduction or name the simplest candidate examined and the behavior its removal would break.
- Reject downstream null checks, catch blocks, coercions and fallback defaults for states the producer can exclude. Require the upstream contract to exclude the state.
- Allow a defensive operation only when a failing test proves the required behavior at an unavoidable boundary and a simpler upstream change cannot satisfy it. Preserve required security checks and validation.

### Scorecard

Write one row per source suggestion in the assessment before handing off work. Keep the scorecard separate from tracker statuses and the one-line finding grammar.

| Field | Evidence |
|---|---|
| Source and symptom | Source, full ID when assigned, SHA, location, expected and observed behavior |
| Review pass | Current pass, earliest eligible pass, first report by any source, first report by this reviewer or none, missed passes and supporting SHAs |
| Cascade | Parent and child full IDs when assigned, causal evidence, responsible recommendation, reviewer and point change |
| Bug source | Specification failure or code failure for each confirmed defect, with the approved spec revision and supporting evidence |
| Fence to reject | The local patch that would hide the cause, or none |
| Structural cause | First point where the contract breaks, or evidence that the state is unreachable |
| Subtractive directive | Behavior to preserve and logic to eliminate or consolidate |
| Cost | Estimated net production LOC and cyclomatic complexity change for the suggestion and the simplest valid alternative |
| Grade and decision | Correctness, minimalism, reason and disposition |

- Estimate net LOC as additions minus deletions. Separate tests and generated files. Measure complexity across all affected functions with the same tool before and after, or label a count of added minus removed decision points as a proxy.
- Justify every positive LOC estimate by explaining why deletion or simplification falls short. Reject unjustified growth. Reject any increase in complexity without a reproducible violation of the approved spec.
- Grade **correctness** as proven, unproven or contradicted. A proven simplification requires evidence of redundancy and unchanged behavior. Grade **minimalism** as subtractive, neutral, necessary growth or avoidable growth. Mark a missing remedy unassessed. Score the source proposal separately from Reviewer's alternative.
- Rank sources on the same candidate by the fraction of distinct claims proven, then by lower missed-pass rate across this PR, then by higher cascade points, then by the fraction of proposed remedies that preserve correctness and avoid unnecessary growth. Show counts and denominators. Leave missing samples unranked. Never use rank to decide a claim.
- **Require** a correction for a proven in-scope violation. Reject a costly remedy independently. Keep the defect blocking if no compliant design is available. Escalate the constraint to the user.
- **Suggest** a verified behavior-preserving simplification as optional. **Withhold** speculative, contradicted or out-of-scope work. State what evidence would change the decision. Neither outcome authorizes a change or closes an issue.

### Measure missed review passes

- Number independent review rounds from pass 1 within the task or PR. Carry the local history into the PR. A retry, duplicate comment or publication of an already reviewed SHA does not start a new pass.
- Keep a pass log in the task evidence. Record each reviewer's identity, base and candidate SHAs, applicable spec revision, assigned scope, completion and findings, including clean passes.
- On confirmation, check every reviewer, including Reviewer itself, against the same root cause through the first independent reporting round. Use the original report pass even if confirmation came later. Stop counting once the issue was shared.
- Count an opportunity only for a completed independent review where the defect was in scope and detectable with the evidence available then. Replay the reproducer against that SHA or cite the earlier code and governing requirement. Record the evidence for each charged miss.
- Count one miss per eligible reviewer, cause and pass where the reviewer failed to identify it. Credit equivalent reports under different wording or IDs. A later discovery preserves earlier misses.
- Exclude newly introduced defects from earlier passes. Exclude unavailable evidence, unknown history, skipped reviews and out-of-scope paths. Never penalize an unproven claim or require another push to establish history.
- Report **missed-pass rate** as missed opportunities divided by eligible opportunities, with counts and pass numbers. Lower is better. Mark zero opportunities unassessed. Recompute when evidence changes.

### Penalize cascading claims

- Start each reviewer at zero cascade points per PR, carrying forward local passes. Deduct one point for each distinct confirmed defect caused by that reviewer's adopted recommendation. Apply the same rule to Reviewer’s own directives.
- Trace the child to the immediate parent claim and its fix. Cite the prior justification, recommendation, before and after SHAs and evidence that the fix introduced the failure. Shared lines or timing alone prove nothing.
- Record the cascade even if the original claim was valid. Preserve its correctness grade. Charge the reviewer responsible for the harmful recommendation. Discovering the child carries no penalty.
- If Coder independently introduced the fault, record the cause without charging the reviewer. Leave uncertain attribution pending. Recompute when evidence changes.
- Count each child once per responsible reviewer across duplicate reports and passes. For longer chains, score each direct link once. Show the total and supporting IDs alongside missed passes.
- Follow the [cascade rules](ISSUE_TRACKING.md). Scoring changes no tracker status. Preserve `cascade-of:<full ID>` during authorized triage. Obtain explicit user approval before red-lighting, fixing or closing a cascade.

### Classify the bug source

- Ask whether an implementation that fully followed the approved spec could still produce the demonstrated failure. Use the version that governed the candidate.
- **Specification failure** — Yes. Cite the approved objective, the relevant spec section and the missing, ambiguous or conflicting limit that allowed the failure. Propose a precise constraint and a failing acceptance example for human approval before assigning implementation.
- **Code failure** — No. Cite the requirement or acceptance criterion and the path that violates or bypasses it. Give Coder the reproducer and the existing constraint to enforce.
- Leave the source unset for unproven claims, disproved claims and optional improvements. Spec silence alone does not prove a defect. If the governing spec is unavailable, report the evidence gap and defer attribution.
- Keep the bug source separate from the reporting bot's grade and the revision that introduced the issue.

## Hand off one specification per cause

- Consolidate proven cases by cause in the task evidence. Give Coder the IDs, bug source, governing requirement, supported inputs, expected outputs, invariant, failing check and cost target. Keep line-level patch proposals out of the assignment.
- Obtain human approval before changing scope, approved specs, contracts or locks. In factory work route decisions through Leader and Specer. Keep hidden tests private.
- For interacting patches, preserve the prior candidate in Git and regenerate the affected implementation from the consolidated specification in a clean local revision. Preserve unrelated work, proving tests and locked paths. Use a direct deletion when it suffices.
- Recheck required behavior, actual LOC and complexity on the revised SHA. Reject displaced branches and redundant defenses. Reopen the assessment only for changed evidence, requirements or affected code.
- Keep iterations local. Publish once per authorized checkpoint after the submission gates pass. Factory publication also requires Reviewer and Tester clearance on that exact SHA. A new bot comment alone triggers neither a fix nor a push.

## Calibration examples

For the three cases below, suppose one bot proposed the first two patches and another proposed the third. The second ranks first with 1/1 proven and 1/1 acceptable remedies. The first scores 1/2 and 0/2. Its mapper defect still blocks clearance.

- **Unreachable null** — A required constructor rejects null on every supported path. Withhold a second guard (+3 LOC, +1 decision). The claim is contradicted and the growth avoidable.
- **Real defect, poor remedy** — A mapper drops a required ID. A round-trip test fails. Reject three consumer fallbacks (+9 LOC, +3 decisions). Require ID preservation through the mapper by removing the lossy projection (−2 LOC, 0 decisions).
- **Necessary growth** — An untrusted request bypasses validation. A failing test proves the required rejection. No upstream producer is under our control. Accept one boundary check (+2 LOC, +1 decision) if existing validation cannot enforce the rule.

### Same symptom, different source

- **Specification failure** — The approved goal requires lossless export. The export spec omits the required identifier from its field list. Following the list loses the ID. Seek approval to include it and require a round-trip check.
- **Code failure** — The approved export spec already requires the ID. The mapper drops it. Fix the mapper against the existing round-trip requirement.

### Late discovery

- A reviewer first flags the mapper defect on pass 3. The same reproducer fails on passes 1 and 2 within that reviewer's scope. Record two misses and three opportunities (2/3).
- Another reviewer covered only security in passes 1 and 2 and independently found the mapper defect during a full pass 3. Record 0/1.
- If pass 3 introduced the defect, both reviewers score 0/1 for this cause.

### Cascade attribution

- Reviewer A recommends dropping duplicate rows by name. The adopted change loses distinct customers with the same name. Reviewer B reports the loss twice. Charge A −1 and B 0.
- If B's subsequent recommendation causes a separate defect, charge B −1 for that link. A stays at −1.
