# Issue Tracking

This document specifies the **persisted `review.md` store**: how the finding grammar defined in [REVIEW_METHOD.md § Finding Grammar](REVIEW_METHOD.md#finding-grammar) is applied to the on-disk review directory. The status tokens, severity values, and ID prefixes are defined there and imported here — this file does not redefine them; it says where they are written and how the files are kept in sync.

- Store review output in `~/reviews/<repo>-pr-<number>/`.
- Use `review.md` as the index file. It contains only `# META` and `# SUMMARY`.
- Use `feedback.md` as the external feedback ingress file.
- Use `task.md` as the factory team's task context file ([TASK_FILE.md](TASK_FILE.md)).
- Store every issue's detail record in its own `<ID>.md` file.
- `review.md` never contains detail records.
- Migrate legacy files from `~/reviews/<repo>-pr-<number>-review.md`.
- Preserve all issue history during migration.
- Start `review.md` with `** WARNING do not delete review entries ever **`.
- Put `# META` first.
- Put `# SUMMARY` second.
- No other top-level sections.

## Feedback ingress

- `feedback.md` is a sibling of `review.md` in the review directory.
- External systems (CI, other agents, human notes) write feedback points to `feedback.md`.
- `feedback.md` is append-only from external writers. The reviewer does not edit it directly.
- Each feedback entry should include enough context to trace back to its source.

### Processing feedback

Run this procedure during Stage 0, after reading existing review state:

1. Read PR comments from the PR's own scope for new feedback. Review all comments and update `review.md` accordingly.
   - Do not filter anyone's comments. Include all commenters, including bot accounts.
2. Run `wc -l ${FEEDBACK_FILE}` to check if `feedback.md` has content.
3. If the file has content:
   - Move `feedback.md` to `feedback.lock.md` (atomic swap to prevent concurrent writers from losing entries).
   - Touch `feedback.md` to create a new blank file (external writers can resume appending immediately).
4. Read `feedback.lock.md`, record each feedback point, and open or update review issues using the normal opening flow.
5. Delete `feedback.lock.md` after all entries have been processed.

## Task file

- `task.md` grammar and rules: [TASK_FILE.md](TASK_FILE.md).

## Review handling rules

### Never ignore review points

- Every review point from any source (PR comments, feedback.md, reviewer findings) is tracked.
- No finding is silently dropped, filtered, or skipped.

### NEEDS_REVIEW usage

`NEEDS_REVIEW` has strict limits. It is for engineering concerns only.

- `NEEDS_REVIEW:reviewer` — the reviewer is uncertain whether a finding is valid and needs the user to decide.
- `NEEDS_REVIEW:coder` — the coder believes the fix is problematic and is pushing back with evidence.
- `NEEDS_REVIEW:cascade` — the claim was caused by a prior review claim's fix (cascade pre-check). The detail file must name the prior claim in `cascade-of:<full ID>`. Agents must never fix a cascade item without the user's explicit approval.
- `NEEDS_REVIEW:external` — the coder's closing verdict on an external reviewer's claim, explained in the reviewer's thread and awaiting its agreement (review-triage § External claims).

When asked to provide a list of open `NEEDS_REVIEW` items, list `:reviewer`, `:coder`, `:cascade`, and `:external` items. For each, explain with evidence the problem and the reason for the `NEEDS_REVIEW` status.

### Coder obligations for OPEN issues

- Before acting on any issue, read the full `<ID>.md` detail file. Do not decide, push back, or categorise based on the title alone.
- Keep every unresolved issue visible. Assign fixes for confirmed in-scope defects through the [Reviewer gate](REVIEWER_GATE.md). An `OPEN` entry alone does not authorize edits.
- The coder may push back by moving to `NEEDS_REVIEW:coder` only for valid engineering reasons:
  - The fix breaks prior fixes.
  - The fix will regress security.
  - The fix has a logical mistake.
  - The fix violates the design.
- These are not valid reasons to push back:
  - "Too much work."
  - "Too big a change."
  - "Not in scope for this PR."
- When the coder pushes back, they must update the detail record in `<ID>.md` with evidence explaining the problem that prevents the fix.

## Review directory layout

- `review.md` is the index: META and SUMMARY only.
- Every issue gets its own `<ID>.md` file at creation time.
- No detail records in `review.md`. Ever.
- One detail file per issue ID.

### Allowed files

- The review directory holds these files at its root:
  - `review.md`
  - `feedback.md`
  - `feedback.lock.md` — transient, during feedback processing.
  - `task.md`
  - `log.md`
  - `<ID>.md` detail files
- Do not create subdirectories in the review directory.
- Do not write any other file into the review directory or anywhere under `~/reviews/`.
- Do not put git clones, worktrees, or checkouts under `~/reviews/`.
  - Scratch checkouts go in `mktemp -d`.
  - Remove a scratch checkout after use.
- Do not save PR comment dumps, external-review snapshots, or claim maps (`sources/`, `external-review-*.json`, `comments-*.json`).
  - Record each point as an issue instead.
- Do not place symlinks or copies of Git-tracked files under `~/reviews/`.
- Do not save copies or backups of `review.md` or detail files (`history/`, `pre-*.md`, `*-backup.md`).
- Do not save full logs or raw tool output (`*.log`, `evidence/`, `rebase-*`).
- Do not save patches, bundles, probe scripts, or test specs (`*.patch`, `*.bundle`, `*.cjs`, `*.spec.ts`).
- Do not save coverage, checklist, or audit write-ups (`coverage.md`, `anti-patterns-*/`, `premerge-*.md`).
  - Full-review coverage goes in `review.md` per REVIEW_METHOD.md § Evidence of completion.
- Do not save session notes, handoffs, or integration notes (`integration.md`).
  - Session state goes in `task.md` `# STATUS`.
- Temporary output goes in `mktemp` or `mktemp -d`.

### Evidence

- Record the observed behavior and its cause in `<ID>.md`.
- **Never copy a whole file into the review store**, even a one-line file or a file split across excerpts.
- Cite committed code in `evidence:` as `repo:hash:path:line`.
- Use the repository name, reviewed commit SHA, repository-relative path and 1-based line number.
- If the excerpt would cover the whole file, omit it and give the reference alone.
- Include a [short code excerpt](../style/CODE_SNIP.md) in `evidence:` when it helps prove the issue or [find recurring bugs](QMD_BUGS.md).
- Prefer the distinctive condition or call that caused the failure.
- Quote the fewest relevant lines verbatim, typically 2–5 lines.
- Preserve existing evidence and response history.
- Quote the failing assertion or error lines from a log, not the log.
- Use durable references for Git and GitHub evidence.
  - A commit is cited by SHA.
  - A test is cited by `<sha> <file:case>`.
  - A PR comment or review is cited by its URL.
  - A CI run is cited by its URL.
- **The committed red test is the proof of the bug.**
  - Record it as `redlight:<sha> <file:case>`.
  - Rerunning that test at that SHA reproduces the failure.
  - Do not save red or green test output, logs, patches, or bundles as extra proof.
  - Quote the one failing assertion line in `evidence:` when it helps the reader.
- Do not keep a separate evidence copy of anything a SHA or URL already reaches.

## META section

- `# META` stores grepable review metadata.
- Place `# META` immediately after the warning line.
- Required: `repo:`.
- Required: `pr:`.
- Required: `branch:`.
- Required: `base:`.
- Required: `head:`.
- Required: `reviewed:`. Last review datetime as `<yyyy-mm-dd HH:MM>`. Overwrite on each review, do not append.
- Required: `open:`.
- `open:` contains every not-closed issue ID, comma-separated with no spaces.
- Not-closed statuses are `OPEN`, `NEEDS_REVIEW:reviewer`, `NEEDS_REVIEW:coder`, `NEEDS_REVIEW:cascade`, `NEEDS_REVIEW:external`, `DEFERRED`, and `UNPROVEN`.
- If there are no not-closed issues, write `open:none`.
- Update `open:` on any status change, including moves to `UNPROVEN` and `OUT_OF_SCOPE`.
- Do not list closed IDs in `open:`. Closed statuses are `CLOSED verified:<yyyy-mm-dd>`, `WILL_NOT_FIX`, `OUT_OF_SCOPE`, and `INVALID`.
- The `open:` key name is legacy; it tracks not-closed IDs, not only issues with status `OPEN`.
- Add other grepable metadata only as `key:value` lines under `# META`.

## SUMMARY section

- Keep `# SUMMARY` as one flat checkbox list.
- Do not add headings.
- Do not add tables.
- Do not add verdicts.
- Do not add checks.
- Do not add prose.
- Keep exactly one summary item per issue ID.
- Each item uses the finding grammar line format from [REVIEW_METHOD.md § Finding Grammar](REVIEW_METHOD.md#finding-grammar).
- Put a quick-ref on the summary line and the [evidence](#evidence) in `<ID>.md`.
- The status tokens, severity values, and ID prefixes are defined in REVIEW_METHOD.md. Do not redefine them here.
- The `<title>` is a short label, not a description. Keep it under one line. Full details go in `<ID>.md`.
- Use `[ ]` for not-closed issues; `[x]` for closed issues. Do not use `[?]`.
- Not-closed statuses: `OPEN`, `NEEDS_REVIEW:reviewer`, `NEEDS_REVIEW:coder`, `NEEDS_REVIEW:cascade`, `NEEDS_REVIEW:external`, `DEFERRED`, `UNPROVEN`.
- Closed statuses: `CLOSED verified:<yyyy-mm-dd>`, `WILL_NOT_FIX`, `OUT_OF_SCOPE`, `INVALID`.
- Do not put a category token after the ID.
- Put location keys in the title text.
- Sort by prefix order (`B`, `SEC`, `I`, `S`, `O`, `D`, `T`, `M`), then by issue ID within each prefix.
- Use `- none` when there are no issues.
- Keep `# SUMMARY` in `review.md`.
- Never move summary items out of `review.md`.
- Align checkbox state with `open:` in `# META`.
- Align summary status with the `status:` in the issue's `<ID>.md` file.

## Detail files (`<ID>.md`)

- Every issue gets its own `<ID>.md` file at creation time.
- `<ID>` is the full ID including the SID — `D4.2kQ7hVb1nZx0LpR4sT9WdC.md`, never `D4.md`.
- The file contains the full detail record for that issue.
- Required field: `ID:`.
- Required field: `type:`.
- Required field: `severity:`.
- Required field: `title:`.
- Required field: `file:`.
- Required field: `pr:`.
- Required field: `status:`.
- Required field: `description:`.
- Required field: `evidence:`.
- Required field: `fix:`.
- Required field: `reverify:`.
- `fix:` records the reviewer's **suggested** fix — untrusted input kept for the record; the coder designs the actual fix from its own trace ([CODER.md](../factory/CODER.md) §5, review-triage skill).
- The detail `status:` value must match the status in that issue's `# SUMMARY` item.
- Valid detail statuses are `OPEN`, `NEEDS_REVIEW:reviewer`, `NEEDS_REVIEW:coder`, `NEEDS_REVIEW:cascade`, `NEEDS_REVIEW:external`, `DEFERRED`, `UNPROVEN`, `CLOSED verified:<yyyy-mm-dd>`, `WILL_NOT_FIX`, `OUT_OF_SCOPE`, and `INVALID`.
- Optional field `redlight:` — `pending`, `n/a-docs` (doc-claim or style-claim: a claim against a non-executable artifact, or a style-only code change with no observable behavior difference — no test constructable, whatever the size of the change), `<sha> <file:case>` of the committed failing test, or `disproof <sha> <file:case>` of the committed green disproof test, per the review-triage skill (`~/agents/skills/REVIEW_TRIAGE.md`).
- Field `justification:` — required on every fix-path close (review-triage `close` refuses without it): why the fix resolves the defect class fully and will not compound. This is the record the cascade procedure audits when a later claim cascades from this fix.
- Never delete a detail file.
- Never truncate a detail file to a stub.
- Update the detail file in place when status changes.

## Opening an issue

- Give every finding a full ID per [REVIEW_METHOD.md § ID format](REVIEW_METHOD.md#id-format): `<prefix><n>.<SID>`, with a fresh SID (UUIDv4 → fixed-width 22-char base62) generated at creation via `~/agents/bin/sid.py`.
- The SID is immutable. When an issue is carried into another PR or review directory, keep its SID; only the short number may be reassigned to the directory's sequence.
- Before opening, check the finding is not an existing issue travelling under another number: search by SID (`rg <SID> ~/reviews`) and by file/title for cross-PR parents.
- Include enough context to re-verify the finding later.
- Use the ID prefix rules from `# SUMMARY`.
- Severity values are `CRITICAL`, `HIGH`, `MEDIUM`, and `LOW`.
- Record [evidence](#evidence) that lets the reviewer verify the issue.
- Never open an issue without evidence.
- Create `<ID>.md` with the full detail record.
- Add the ID to the `open:` line in `# META`.
- Add one unchecked `- [ ] <ID> - OPEN [<SEVERITY>] - <title>` item to the flat list in `# SUMMARY`.
- Include `pr:` in the detail record when the issue comes from cross-PR parent/child tracking.
- Use `NEEDS_REVIEW:reviewer` when the reviewer is uncertain or needs human input.
- Use `NEEDS_REVIEW:coder` when the coder pushes back with evidence that the fix is problematic.
- Never drop an uncertain finding silently.

## Closing an issue

- When a fix is confirmed, update the entries in place.
- Remove the ID from the `open:` line in `# META`.
- Change its `# SUMMARY` prefix to `- [x] <ID> - CLOSED verified:<yyyy-mm-dd> [<SEVERITY>] - `.
- Update `status:` in `<ID>.md` to `CLOSED verified:<yyyy-mm-dd>`.
- Add `commit:`, `reverify:`, and `fixed:` to `<ID>.md` if missing.
- A fix-path close also records `justification:` — why the fix resolves the class fully and will not compound; a disproof close records the green test instead.
- Keep the original summary, description, file reference, PR reference, and evidence intact.

## Changing an issue status

- The reviewer may move an issue to `NEEDS_REVIEW:reviewer` when uncertain or needing human input.
- The coder may move an issue to `NEEDS_REVIEW:coder` when pushing back on a fix with evidence.
- The coder may move an issue to `OUT_OF_SCOPE` or `UNPROVEN` only via the review-triage skill (`~/agents/skills/REVIEW_TRIAGE.md`), with the required evidence recorded.
- The agent performing triage may move an issue to `NEEDS_REVIEW:cascade` via the cascade pre-check, with `cascade-of:` recorded. Only the user may move it out of that state.
- An external claim (`source:external`) moves to `OUT_OF_SCOPE` or `CLOSED verified:` only via `NEEDS_REVIEW:external` and the external reviewer's recorded agreement (`reviewer-ack:`), per the review-triage skill.
- Only the user/human may move an issue to `DEFERRED`. Agents must never set this state.
- Only the user/human may move an issue to `WILL_NOT_FIX`. Agents must never set this state.
- KG review may record `INVALID` only with conclusive disproof from the current checkout. Use `review_triage.py --dir <store> invalidate <full ID> --evidence <citation> --why <reason>`. The command preserves the original claim and appends `disproof:`, then checks the store. It closes an eligible internal item in the summary and removes it from `open:`. For an external claim it records `proposed:INVALID` and awaits reviewer acknowledgement under `NEEDS_REVIEW:external`.

For `NEEDS_REVIEW:reviewer`:

- Keep or add the ID in the `open:` line in `# META`.
- Keep the `# SUMMARY` checkbox unchecked and change the summary status to `NEEDS_REVIEW:reviewer`.
- Update `status:` in `<ID>.md` to `NEEDS_REVIEW:reviewer`.

For `NEEDS_REVIEW:coder`:

- Keep or add the ID in the `open:` line in `# META`.
- Keep the `# SUMMARY` checkbox unchecked and change the summary status to `NEEDS_REVIEW:coder`.
- Update `status:` in `<ID>.md` to `NEEDS_REVIEW:coder`.
- Add evidence in `<ID>.md` explaining why the fix is problematic.

For `NEEDS_REVIEW:cascade` (set by the cascade pre-check; only the user moves it out):

- Keep or add the ID in the `open:` line in `# META`.
- Keep the `# SUMMARY` checkbox unchecked and change the summary status to `NEEDS_REVIEW:cascade`.
- Update `status:` in `<ID>.md` to `NEEDS_REVIEW:cascade`.
- Add `cascade-of:<full ID of the prior claim>` and an explanation of how that claim's fix led to this one. The entry is invalid without it.
- Do not red-light, fix, or close a cascade item without the user's explicit approval.

For `DEFERRED` (human-only — agents must never set this state):

- Keep or add the ID in the `open:` line in `# META`.
- Keep the `# SUMMARY` checkbox unchecked and change the summary status to `DEFERRED`.
- Update `status:` in `<ID>.md` to `DEFERRED`.
- Add `defer:<yyyy-mm-dd> - <reason>` in `<ID>.md` when the reason is known.

For `WILL_NOT_FIX` (human-only — agents must never set this state):

- Remove the ID from the `open:` line in `# META`.
- Change its `# SUMMARY` prefix to `- [x] <ID> - WILL_NOT_FIX [<SEVERITY>] - `.
- Update `status:` in `<ID>.md` to `WILL_NOT_FIX`.
- Add `decision:<yyyy-mm-dd> - <reason>` in `<ID>.md` when the reason is known.

For `OUT_OF_SCOPE` (coder-set, triage procedure only):

- Remove the ID from the `open:` line in `# META`.
- Change its `# SUMMARY` prefix to `- [x] <ID> - OUT_OF_SCOPE [<SEVERITY>] - `.
- Update `status:` in `<ID>.md` to `OUT_OF_SCOPE`.
- Add `scope:<micro-spec|steering|scope-creep> - <reason>` in `<ID>.md`. The entry is invalid without it.

For `UNPROVEN` (coder-set, red-light procedure only):

- Keep or add the ID in the `open:` line in `# META`.
- Keep the `# SUMMARY` checkbox unchecked and change the summary status to `UNPROVEN`.
- Update `status:` in `<ID>.md` to `UNPROVEN`.
- Record the attempted probe and its passing result in `evidence:`.
- Cite a committed test with `repo:hash:path:line` and the test case name.
- Describe an uncommitted probe and how to reproduce it.

## Reopening an issue

If a fix is reverted or no longer holds:

- Add the ID back to the `open:` line in `# META`.
- Change its `# SUMMARY` prefix to `- [ ] <ID> - OPEN [<SEVERITY>] - `.
- Update `status:` in `<ID>.md` back to `OPEN`.
- Add `reopened:<yyyy-mm-dd> - <reason and sha if known>` in `<ID>.md`.

## Structural rules

- Never rewrite the review directory from scratch.
- Never put inline detail records in `review.md`.
- Never delete `<ID>.md` files.
- Never truncate `<ID>.md` files to stubs.
- Never move `# SUMMARY` out of `review.md`.
- Never remove an issue from `# SUMMARY`.
- Never create index sections beyond `# META` and `# SUMMARY`.
- Do not create files or directories in the review directory beyond § Allowed files.
- Do not create a separate cross-PR tracking section. Cross-PR parent/child context belongs in each issue's `pr:` field.
- Multiple agents work with these files concurrently. Structural changes break their references.
- State must match across all three places:
  - `open:` in `# META`
  - checkboxes and status tokens in `# SUMMARY`
  - `status:` in the issue's `<ID>.md` file

## Review log

- Keep a persistent `log.md` alongside `review.md`.
- `log.md` records what was checked at each commit.
- `log.md` is append-only.
- Never delete existing `log.md` entries.
- Never edit existing `log.md` entries.
- Never reorder existing `log.md` entries.
- Every `log.md` entry is a permanent record.
- Append a new entry every time the reviewer checks the code.
- Append an entry even when there are no new commits.
- Each file checked gets one line.
- Log only files actually read or verified in that pass.
- Do not log every file in the diff unless every file was checked.
- Use this log line format: `<datetime> - <git-hash> - <issue-id>:<status> - <path> - <summary of check>`.
- Use `log.md` to audit which files were checked.
- Use `log.md` to audit what was checked in each file.

## Reference example

````md
~/reviews/<repo>-pr-<number>/
  review.md
  feedback.md
  task.md            # grammar: TASK_FILE.md
  B1.1Z0njAzGj6F7oezIwcQD7g.md
  B2.4RQ0TSM6xX75zFFiKHBoDj.md
  log.md

# review.md
** WARNING do not delete review entries ever **

# META
repo:<repo>
pr:<number>
branch:<branch>
base:<base-branch>
head:<head-sha>
reviewed:<yyyy-mm-dd HH:MM>
open:B1.1Z0njAzGj6F7oezIwcQD7g

# SUMMARY
- [ ] B1.1Z0njAzGj6F7oezIwcQD7g - OPEN [HIGH] - Short title `path/file.ts:10`
- [x] B2.4RQ0TSM6xX75zFFiKHBoDj - CLOSED verified:2026-06-11 [MEDIUM] - Short title `path/file.ts:42`

# B1.1Z0njAzGj6F7oezIwcQD7g.md
## B1.1Z0njAzGj6F7oezIwcQD7g
ID:B1.1Z0njAzGj6F7oezIwcQD7g
type:BUG
severity:HIGH
title:Short title
file:`path/file.ts:10`
pr:`#<number>`
status:OPEN

description:
<description of the issue>

evidence:
```evidence
<repo>:<reviewed-sha>:path/file.ts:10 — <observed failure>
```

fix:<what needs to change>
reverify:<exact grep/read/test command, or quick-ref to check>

# B2.4RQ0TSM6xX75zFFiKHBoDj.md
## B2.4RQ0TSM6xX75zFFiKHBoDj
ID:B2.4RQ0TSM6xX75zFFiKHBoDj
type:BUG
severity:MEDIUM
title:Short title
file:`path/file.ts:42`
pr:`#<number>`
status:CLOSED verified:2026-06-11
commit:`<short sha>` or `squash to <sha>`

description:
<original description - preserved unchanged>

evidence:
```evidence
<repo>:<reviewed-sha>:path/file.ts:42 — <original observation>
```

fix:<original fix guidance - preserved unchanged>
reverify:<exact grep/read/test command, or quick-ref to check>
fixed:<one-line description of the change>
justification:
```evidence
<why the fix resolves the defect class fully and will not compound>
```

# task.md
<grammar and example: TASK_FILE.md>

# log.md
2026-06-11 09:00:20 - df9fc5386 - B1.1Z0njAzGj6F7oezIwcQD7g:OPEN - path/file.ts - open issue still present
2026-06-11 09:03:14 - df9fc5386 - B2.4RQ0TSM6xX75zFFiKHBoDj:CLOSED verified:2026-06-11 - path/file.ts - fix verified
````
