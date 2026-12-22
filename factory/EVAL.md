# Factory holdout evaluation

## Hidden unit tests

- Leader sends the [silent Tester](TESTER.md#silent-hidden-team-member) the approved spec link and pinned candidate SHA in a private ready notice.
- Tester derives a hidden unit-test suite from the requirements and acceptance criteria. Create and run it from a private temporary directory outside all shared checkouts.
- Keep invocation and raw output out of team chat, shared agent traces, and the PR.

## Live scenarios

- For each [tool slice](SPECER.md#expand-one-vertical-slice-at-a-time) and any other spec-required live scenario, Leader supplies the immutable deployed revision privately.
- Tester runs holdouts against the live candidate in a dedicated evaluation environment using the same external interface a user would use.
- Store the scenarios, fixtures, scoring details, and adapter in a private directory or repository outside the candidate and factory checkouts.
- Grant access to the evaluation worker and authorized Tester only. Use a separate worker identity or isolated CI job with its own credentials. A directory outside the checkout alone does not provide isolation.
- Keep the holdout mount and runner credentials inaccessible to the candidate service. Send scenarios through the public interface as ordinary user traffic.
- Keep runner logs and evaluation deployment traces private. Restrict candidate egress so it cannot send transcripts to logs or services accessible to Coder or Reviewer.
- Pin the private rubric version and verify the deployed build ID before exercising the scenarios. Use fresh per-scenario accounts, sessions, or fixtures where state could carry over.
- For conversations, continue each scenario through the same live session across the relevant turns. Start a new session for the next scenario.
- Maintain the private `golden_cases.jsonl` outside the checkouts. Keep the original skeleton cases and all previously added tool cases in the full suite.
- Before coding a slice, add one or two cases and run the full suite against the last green checkpoint. Verify privately that the new capability checks fail for the expected reason and the prior cases all pass.
- On the candidate, require `100%` pass across prior conversational memory checks and all required tool trajectories. Report that result to Coder with the evaluated SHA and aggregate rubric scores. Keep the detailed run reference private.
- Treat the mandatory trajectory checks as a checkpoint gate. A high weighted score cannot compensate for a failed or unverified required trajectory.

## Score and disclose

- Publish rubric dimension names and weights before the run. Choose dimensions that cover the approved behaviors, including error and recovery paths.
- Judge cases against approved requirements, declared interfaces, and applicable invariants. Use examples to probe pinned core behavior. Leave unspecified edge outputs unscored and check any guarantees that still apply there.
- Award partial credit within dimensions. Compute each dimension as earned points divided by available points across its assigned scenarios. Sum the weighted dimension percentages for the overall score.
- Keep case-level grading criteria, prompts, expected outputs, transcripts, and test logs private. Share aggregate percentages, rubric version, and revision privately with Coder.
- Send only confirmed candidate errors to Reviewer in the [private error handoff](TESTER.md#report-errors-to-reviewer).
- Record the outcome as incomplete if a required check is missing, the candidate revision cannot be verified, or infrastructure prevents grading. A completed check where the candidate fails a criterion earns the appropriate low or zero score.
- Keep holdout results separate from repository test results. Coder uses Tester's verdict to determine whether the candidate cleared testing. Specer handles user-facing status and approval gates.

## Live scenario harness

- Run the factory script on the private worker. Use a worker with Python 3.9 or newer.
- Keep `rubric.json` and the suite command in the private suite directory. The command runs from that directory and receives `FACTORY_EVAL_APP_URL` and `FACTORY_EVAL_REVISION`.
- Have the private adapter verify the pinned deployment, send the app its scenarios, and emit one JSON object on stdout. Use a nonzero exit for infrastructure failure. Keep detailed diagnostics in a private log.
- Supply `--candidate-repo` when its checkout exists on the worker. The harness rejects a suite directory that overlaps that checkout or the factory checkout.

```sh
python3 /opt/factory/scripts/run_factory_eval.py \
  --private-dir /srv/private-eval/project \
  --app-url https://evaluation.example.test \
  --revision 3c9a20f
```

Example `rubric.json` shape with illustrative categories and weights:

```json
{
  "version": "v1",
  "weights": {"workflow": 40, "state": 25, "recovery": 20, "presentation": 15},
  "scenarios": {
    "private-case-a": {"workflow": 5, "state": 4},
    "private-case-b": {"recovery": 3, "presentation": 2}
  },
  "command": ["python3", "run_scenarios.py"]
}
```

Example adapter stdout with awarded points:

```json
{
  "private-case-a": {"workflow": 5, "state": 3},
  "private-case-b": {"recovery": 2, "presentation": 2}
}
```

- The harness emits a `scored` aggregate report for a complete run, including low scores. It emits `incomplete` and exits `2` when it cannot calculate a valid score.
- Verify the required case results privately in the adapter output before authorizing a checkpoint. A `scored` report alone certifies that the suite completed.
