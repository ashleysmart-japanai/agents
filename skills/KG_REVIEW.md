---
name: kg-review
description: Confirm a checkout and its graph paths, verify a review claim, look up the three best review and service precedents, and propose a fix for approval. Use diagnose-bug for code defects. kg_build indexes a named service from steering and microspecs. kg_lookup retrieves evidence from both graphs.
---

# KG review

## Commands and storage

- Script: `~/agents/scripts/build_reviewer_kg.py` (`KG` below).
- `kg_build <service> --repo-root <checkout>` writes `~/agents-secret/kg/service-<service>/graph.json`. Use the checkout under review. A service such as `ontology` selects Markdown paths containing that service name in `steering/` and microspecs in `specs/`. Use the repository name to index its full steering and microspec corpus.
- `kg_context <service> --repo-root <checkout>` confirms the checkout stored in the service graph, gives the service graph's source revision, and prints both graph paths. The shared reviewer graph is `~/agents-secret/kg/reviewer/graph.json`. Its append-only decisions live in `memory.jsonl` beside it.
- `kg_lookup <service> --repo-root <checkout> --finding <store>/<full ID> --top 3 --format json` returns up to three matches total. It takes the best match from each graph when available, then the next review match, filling gaps from either graph. Use `--text` with `--file` or `--diff` for an issue without an ID. Lookup cites a review tracking ID or a documentation path and line.
- `kg_lint <service>` checks the named graph's links and supersession markers. `update` and `lint` refresh and check the shared reviewer graph.
- Every command above is an argument to `python3 "$KG"`. Keep graphs and run logs private.

The service graph indexes the text of Markdown sections with source paths and line ranges. Use QMD for source lookup and verify links against the checkout. A `Supersedes: [old text](relative/path.md#heading)` line in a corrected section links that section to the old section. Omit the anchor to supersede a whole document. Keep both sources in the corpus. The old node gets a `superseded_by` pointer and remains available in the graph. Lookup omits superseded material from current guidance.

## Review workflow

1. **Confirm the target first.** Resolve the claim's repository and branch to the checkout under review. Run `kg_context` and tell the user the checkout path, named service, steering graph path, and reviewer graph path before verifying the claim. Resolve ambiguous mappings with the user. Build or refresh the named graph if the selected checkout or source revision changed. Start a private run with `run-start --target <target> --agent <codex|claude>` and record the preflight as `--kind context`.
2. **Verify the claim.** Read the full claim and the cited source in the confirmed checkout. Choose the verification method based on the claimed effect.
   - For a code defect, follow [Diagnose Bug](diagnose-bug/SKILL.md) through the feedback loop, reproduction, and cause. This includes defects in executable test code such as a flaky test or an assertion that passes incorrectly. Stop before applying changes. Record the symptom, reproduction command and result, cause, and origin as `--kind diagnosis`.
   - For a documentation or test nit, inspect the cited text or test directly and cite the current lines that confirm or disprove the claim. Record the evidence as `--kind understanding`.
3. **Mark conclusively disproved claims INVALID.** Log the disproof and stop the fix workflow for that claim. Use `python3 ~/agents/skills/review_triage.py --dir "$STORE" invalidate <full ID> --evidence <citation> --why <disproof>` for a tracked claim. The command updates and checks the store under [Issue Tracking](../review/ISSUE_TRACKING.md). For external claims it records a proposed INVALID pending the existing acknowledgement procedure. Preserve cascade and human-owned states. If the evidence is inconclusive, record what is missing.
4. **Look up the verified issue.** Run `kg_lookup` with the confirmed service, checkout, and full claim ID. Pass `--text` with the confirmed problem and `--log-run "$RUN"`. Use [Bugs like this one](../review/QMD_BUGS.md) for QMD review precedents. Use the shared graph for decisions and service evidence. Log the query and verified prior IDs as understanding evidence. Read the matched steering and microspec sections and the relevant prior decisions. Check which version of each document applies to the code. Treat the lookup as evidence for the fix.
5. **Propose the fix.** Explain the confirmed problem, applicable service contract, relevant review decisions, proposed change, and verification. Cite matching sources as `path:line` or `store/<full ID>`. Surface conflicts and coverage gaps. Save the proposed diff in `$RUN/proposed.patch`. Wait for the user's acceptance and apply only the approved fix. Rerun the original feedback loop for a code defect. Recheck the cited text or test for a nit.
6. **Update both graphs after the verified result.** Append any user-confirmed decision with `remember --confidence verified` and `--supersedes <old ID>` for each decision it explicitly replaces. When an accepted change corrects a service contract, record the new steering or microspec section and its explicit supersession link in the approved docs change. Rebuild the named service KG, run `kg_lint`, then refresh and lint the reviewer KG. Preserve the older nodes and decision history. Surface unresolved conflicts for the user to resolve.

Use `log --run "$RUN" --claim <store>/<full ID> --kind <kind> --text <summary> --evidence <citation>` for material evidence and decisions. `run-report --run "$RUN"` renders the record. Give the user the report and patch paths. Use the [claim-brief format](../style/CLAIM_BRIEF.md) for a single claim and include the full tracking ID for every claim reported. Apply approved fixes per that guide. Run review tracking whenever reading reviewer comments. Run the review-triage workflow only when the user invokes it. Never commit, push, or merge from this workflow.

## Reviewer KG maintenance

- `/reviewer-kg build` → `python3 "$KG" build`.
- `/reviewer-kg update` → `python3 "$KG" update`.
- `/reviewer-kg lint` → `python3 "$KG" lint`.
- `/reviewer-kg remember ...` → `python3 "$KG" remember ...`. Append only user decisions and preserve the original entries.
