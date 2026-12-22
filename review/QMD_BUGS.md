# Bugs like this one

- Use the private QMD collection of all Markdown from `~/reviews` for each verified issue.
- Follow [Issue Tracking](ISSUE_TRACKING.md) and [Review Method](REVIEW_METHOD.md) when reading reviewer comments.
- Refresh once per review and again after changes to summaries or individual claim files.
- Run the commands in a subshell to preserve the target checkout.

```sh
(cd "$HOME/agents/.review-search" && QMD_CONFIG_DIR="$PWD" qmd update -c reviews)
(cd "$HOME/agents/.review-search" && qmd search 'duplicate retry' -c reviews -n 10 --line-numbers)
```

- Replace the example with distinctive terms from the cause and symptom.
- Search again with a distinctive identifier from the [evidence excerpt](ISSUE_TRACKING.md#evidence).
- For example, run `(cd "$HOME/agents/.review-search" && qmd search 'reserveRetrySlot' -c reviews -n 10 --line-numbers)`.
- Try the underlying behavior if the identifier changed.
- Check whether the same condition caused the same failure before calling it a repeat.
- With current embeddings, also try `(cd "$HOME/agents/.review-search" && qmd vsearch 'retry creates a second record' -c reviews -n 10)`.
- Open a matching `<full ID>.md` directly and cross-check its summary in `review.md`.
- For a summary hit, follow the full ID to the detail file.
- Check the recorded response, outcome and any superseding decision before citing a prior.
- Distinguish proposed fixes from accepted decisions.
- Exclude the current claim, stacked copies and wording-only matches.
- Deduplicate by SID across renumbered PRs.
- Prefer decided cases with the same failure mechanism.
- Return up to three verified matches under **Bugs like this one**.
- For a claim brief, put these matches in **Prior evidence** once.
- Give `store/<full ID>`, shared cause, outcome, fix or ruling and detail path for each.
- Label unresolved reports as undecided.
- Keep historical results separate from current findings and their severity.
- Report no verified match when the search succeeds without a relevant prior.
- Report a failed or stale lookup as a coverage gap.
- Continue current-source checks when QMD is unavailable.
- See [installation](../install.md) for setup and recovery.
