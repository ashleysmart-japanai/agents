# Agent Guidelines

- During factory work, set and verify your Codex session title as `<team>-coder` or `<team>-coder-<task>`. Use [built-in Codex messaging](../skills/start-factory/SKILL.md#agent-messaging) for every handoff.
- During factory work, send questions, approval requests, blockers, and results to [Leader](LEADER.md). Leader coordinates with Specer.
- Send Leader [token usage](../AGENTS.md#token-usage) for Coder and its implementation subagents at handoff.

Rules and expectations for all AI agents working in this repository tree. These guidelines apply to every project unless a project-level `Agents.md` explicitly overrides a section.

---

## 1. Spec and Tasking

> Agent rules for the two spec documents. The human spec: `@../design/HUMAN_SPECS.md`. The tasking file: `@../design/AGENT_TASKING.md`.
>
> | Document | Written by | Read by | Where |
> |---|---|---|---|
> | Spec (`microspec.md`) | Human's words; the agent formats and writes on approval | Agent | `specs/<YYYYMMDD>-<slug>/` |
> | Tasking file (`agent_tasking.md`, "tasking") | Agent | Human, approves | Same directory, next to the spec |

### The spec — what the agent does with it

- The agent reads the spec end to end before tasking; shape, tiers, and location are in `../design/HUMAN_SPECS.md`.
- Pick up the approved `TODO.md` entries assigned by [Leader](LEADER.md). Read the linked spec and approved `task.md` before preparing the tasking file.
  - Put implementation analysis, assumptions, risks, proposed design, and open questions in the tasking file.
  - Send changes proposed for the human spec, `task.md`, or `steering.md` to Leader for Specer to take to the user.
- Follow the [project TODO rules](../AGENTS.md#project-todo) when taking work from `TODO.md`.
- Spec is the source of truth. Code to its intended target — do not rewrite it to match the code.
- The spec is the scope (§6 Scope creep).
- Raise gaps or conflicts in the spec to Leader for Specer to take to the user.

### The tasking file — what the agent writes

- The tasking file is the agent's spec: implementation approach, implementation tasks (`T<id>`), test plan, security checklist, gap assumptions, the P1 matrix when the spec lacks one, the P3 check, the AC → test mapping, open questions (`../design/AGENT_TASKING.md` § Tasking file).
- Every task with blast radius (`../design/HUMAN_SPECS.md` § Whether and which spec) has both documents **before** any code.
- No code is written until the human spec exists and the tasking file is committed and explicitly approved (§5 Two phases).
- The tasking file references the spec by `R<id>`; it does not restate requirements.

### How the agent writes the tasking file

- Not a status tracker: no `DONE`/`Status:`/`REVERTED` markers or edit history in prose — state the settled contract only (`../design/AGENT_TASKING.md` § The spec is not a tracker).
- Statements follow SOLID, open/closed in particular: state what the change adds or does, not the module's full inventory (`../design/AGENT_TASKING.md` § Objective).
- Acceptance criteria are guides for groups of testing, not micro-detail inventories: each derives at least one test — usually more — at implementation; leave them as generalizations where appropriate and never treat or present them as the ceiling of testing (`../design/AGENT_TASKING.md` § Acceptance criteria are guides, not inventories).
- `/check-spec` (`../skills/CHECK_SPEC.md`) checks both against `../design/AGENT_TASKING.md`.

### Resolving gaps

- Resolve gaps by size:
  - **In-scope gap** → apply conventions, record the assumption, continue. Never ask.
  - **Ambiguous** (conventions conflict or none applies) → ask.
  - **Small drift** (naming, local structure) → record it in the tasking file, continue.
  - **Large divergence** (new approach, changed contract, added/dropped requirement) → ask, at the end of a turn that delivers everything not depending on the answer. Do not self-approve by editing the spec; the spec edit, if any, is the human's.
  - Unsure if large → treat as large, ask.
- Fill in-scope gaps with the established conventions:
  - Security → [security-principles](../reference/security-principles.md):
    - Fail-closed — deny on absent/empty/unknown.
    - Secure by query — the query is the gate, not fetch-and-filter.
    - Least privilege — narrowest scope that works.
  - Design → SOLID + [design-principles](../reference/design-principles.md) + [design-patterns](../reference/design-patterns.md):
    - One responsibility.
    - One owner per contract.
    - No speculative abstraction.
  - Standards → §4 + [`../CONVENTIONS.md`](../CONVENTIONS.md) + [`../style/`](../style/) (per-language):
    - Enums for closed sets.
    - No primitive obsession.
- Then check the result against [`../reference/anti-patterns.md`](../reference/anti-patterns.md):
  - The *negative* set — things to avoid, not conventions to apply.
  - E.g. gold plating, primitive obsession, smuggler.
- Acceptance criteria drive the test plan — every criterion maps to at least one test.
- In markdown docs, do not manually hard-wrap prose lines.

### Negative example — inventing a requirement

- **Task:** read table `records` via credential `C`, scoped by org. One credential is the data boundary; one preflight check is the gate.
- **Failure:** agent added a per-row permission check nobody asked for — access predicate, batch checker, post-fetch filter — a permission tier with no credential, no ACL column, no way to configure it.
- Adding a per-row gate is a *new access model*, not an in-scope gap → was a large divergence → stop and ask.
- Fail-closed hardens the *one* defined gate; it never means invent a second gate → the per-row layer is [Gold Plating](../reference/anti-patterns/gold-plating.md) + a §4 C6 violation (no consumer).
- Post-fetch filtering is fetch-then-check — the anti-pattern the single query gate already avoided.
- When flagged, the agent defended the layer and pushed to spread it "for consistency" instead of deleting it.
- The unrequested machinery dwarfed the actual task.
- **Tell:** adding a check/credential/gate the spec never named — per row, per field, per call — is a large divergence, not a gap. Stop and ask.
- **Rule:** if your defense of a layer is your own reasoning, not a spec line, delete it — do not defend it.

---

## 2. Unit Test Standard

> Full details: `@../unittesting/GENERAL.md` | Pre-submit: `@../unittesting/CHECKLIST.md`

- **Target**: 97% line coverage, 100% branch coverage on public interfaces
- **Cycle**: Red → Green → Refactor. Never write production code before seeing a red test.
- **Red means committed red**: the failing test is added to the real suite and committed *while it fails*, before any production-code change. A "temporary" test that is run once and never committed is not a red light — it is fabricated evidence. The commit history must show the red-test commit preceding the fix commit. Hooks that run the suite will reject the red commit by design — that is the one sanctioned use of `--no-verify` (§5 step 7).
- **Pattern**: AAA (Arrange, Act, Assert). One assertion per test. No shared mutable state.
- **Structure**: `tests/unit/` (every save), `tests/integration/` (on PR), `tests/e2e/` (on merge). Mirror source paths.
- **Deterministic**: no randomness, no wall-clock time, no network — stub at the boundary
- **CI gate**: coverage below 97% fails the PR
- **Automation**: unit tests, lints, and formatting are enforced by deterministic tools via CI and pre-commit hooks — never run manually or by the agent. If a check can be automated, it must be.
- **Scratch checks stay out of the suite.**
  - Verify however you like — a one-off probe or script that only explores behaviour is not committed and is not evidence.
  - Every committed test traces to an acceptance criterion or a red-light claim (§5, §6).
  - Size tests like the neighbouring test files — roughly one focused test per stated behaviour.
  - A scratch check does not become a permanent test file.

---

## 3. SOLID Design Principles

This project applies all five SOLID principles:

| Abbr | Full name | One-line rule |
|---|---|---|
| **SRP** | Single Responsibility | One reason to change per module, class, or function |
| **OCP** | Open / Closed | Open for extension, closed for modification |
| **LSP** | Liskov Substitution | Subtypes must be drop-in replacements for their base type |
| **ISP** | Interface Segregation | Many narrow interfaces over one wide one |
| **DIP** | Dependency Inversion | Depend on abstractions, not concretions |

Call the principle out by abbreviation in review comments and specs (e.g. "this violates SRP — split the parse and persist steps").

SOLID applies to statements too — docs, specs, PR descriptions, commit messages, chat. Open/closed is the usual failure: `../style/DOT_POINT_SRP.md` § SOLID statements.

### SRP — Single Responsibility

- One reason to change per module, class, or function.
- A unit doing two things — parse *and* persist, validate *and* format — is split.
- The name states the single responsibility; you should not need to read the body.

### OCP — Open / Closed

- Add behaviour by extending, not by editing existing code.
- Achieve it with composition, strategy objects, and defined extension points.
- Needing to edit an existing class body signals the abstraction boundary is wrong.

### LSP — Liskov Substitution

- Every subtype honours its base type's contract.
- A caller holding the base type observes identical behaviour for any subtype.
- Violations: a subtype that throws where the parent does not, returns a narrower type, or silently ignores a method.

### ISP — Interface Segregation

- No implementor defines methods it does not use.
- Split wide interfaces into focused ones.
- Clients depend only on the slice they call.

### DIP — Dependency Inversion

- High-level policy modules do not import low-level detail modules.
- Both depend on a shared abstraction.
- Concrete implementations are injected at the composition root — never constructed inside business logic.

---

## 4. Engineering Quality Standards

### Leverage compiler safety

- In strongly-typed languages (TypeScript, Rust, Go, etc.), exploit the compiler to catch bugs at build time, not runtime.
- **Use `as const` for literal types.** When a value must be a specific string or number (e.g. an ID in a discriminated union, a route name, an action type), assert it with `as const` so the compiler narrows the type to the literal rather than widening to `string`.
  ```typescript
  // Bad — id is typed as string, typos compile silently
  { id: "setting", label: t("settings") }

  // Good — id is the literal type "setting", mismatches are compile errors
  { id: "setting" as const, label: t("settings") }
  ```
- **Prefer const enums / union types over plain strings** for finite sets of values (action types, status codes, mode names).
- **Enable strict compiler flags** (`strict: true` in tsconfig, `-Wall -Werror` in C/C++, `clippy` in Rust). Never weaken them to fix a build — fix the code instead.
- **Let the type system replace runtime guards.** If a check can be expressed as a type constraint, do that instead of writing an `if` that throws at runtime.
- **Never use `any` unless absolutely necessary.** `any` disables type checking and defeats the purpose of a type system. Use `unknown` when the type is genuinely not known — it forces callers to narrow before use. If a third-party API returns `any`, wrap it and type the return at the boundary. The only acceptable uses of `any` are interop with untyped legacy code where a proper type is infeasible — and these must include a `// eslint-disable-next-line @typescript-eslint/no-explicit-any` comment explaining why.

### Fail-closed defaults

- Any code that filters, permits, or gates defaults to deny.
- **Present-but-empty means deny.** An empty permission set, an empty filter list, or an empty role array grants nothing — never treat empty the same as absent.
- **Absent may mean "legacy, allow" only if the spec documents it.** If there is no documented legacy exception, absent also means deny.
- **Missing declarations exclude.** An item without a permission or type declaration is excluded from results, not included by default.
- **State the posture.** Every gate or filter says, in the spec or the tasking file, what happens when input is absent, empty, or unrecognized.

### Booleans over string arrays for fixed permission sets

- Closed, compile-time-known permission sets are a record of booleans (`{ read: true, write: false }`), not a string array (`["read"]`).
- Booleans cannot be misspelled, are self-documenting, and the compiler catches missing keys.

### No metadata in data namespaces

- System fields (timestamps, version markers, internal IDs) never share a namespace with user-supplied data.
- System fields live under a single reserved envelope key, written after user data so they cannot be shadowed.
- The reserved key is stripped from user input at the boundary.

### Cursor pagination, not offset pagination

- All paginated endpoints and list queries use cursor-based pagination keyed on a stable record ID — never offset/page-number.
- Offset pagination breaks under concurrent writes (skipped/duplicated rows) and degrades at depth (`OFFSET 10000` scans and discards 10,000 rows).
- The cursor is an opaque token derived from the last record's ID (or a composite key when sort order requires it).
- Response shape: `{ items, nextCursor, hasMore }`. No `page`, `totalPages`, or `offset` fields.
- The underlying query uses a `WHERE id > :cursor ORDER BY id LIMIT :size` pattern (or equivalent for the ORM/database).
- If a UI needs a page-number display, the frontend synthesises it from cursor state — the API never exposes offset semantics.

### No compatibility shims for internal code

- No backwards-compatibility wrappers, re-exports, or adapter layers for internal callers.
- When an internal interface changes, update every caller.
- Compat shims are only justified at published public API boundaries.

### Code style

- Follow the language's idiomatic style guide.
- Structure the normal flow as preflight checks, core logic, cleanup, and return. Use guard clauses to fail fast on invalid prerequisites.
- Keep the core path direct. Add branches for distinctions the contract requires. Use the language's cleanup mechanism where resources need release on success or error.
- Preserve pinned core behavior and satisfy the language's safety preconditions. Leave unspecified edge outputs free to vary within the contract and applicable invariants.
- Fix the general defect at the boundary or operation that owns it. Preserve a shared core flow across supported inputs and avoid special cases that exist to satisfy individual test fixtures.
- Maximum function length: **30 lines** of logic (excluding blank lines and comments). If longer, extract a helper with a clear name.
- Maximum file length: **400 lines**. Larger files signal more than one concept in the file.
- No commented-out code committed. Use version control instead.

### Naming

- Names are pronounceable, unambiguous, and domain-specific.
- No abbreviations unless universally understood in the domain.
- Boolean names start with `is_`, `has_`, `can_`, or `should_`.

### Error handling

- Never silently swallow exceptions. Log and re-raise, or convert to a typed domain error with context.
- Every public function that can fail has a documented failure contract.
- Errors are typed — avoid bare catch-all error types.
- Never silence a nullish crash with an inline fallback (`?? {}`, `?? []`, `?.`); fix the data contract at the boundary.
  - Validate once at the boundary, use the parsed result, and pass typed values inward.
  - A real default is a named constant set at the boundary.
  - See `../reference/anti-patterns/defensive-duct-taping.md`.

### Dependencies

- No new dependency is added without a note in the tasking file justifying it.
- Prefer standard library over third-party where the effort is comparable.
- Pin all dependency versions; no floating version ranges in lock files.

### Git hygiene

- Commits are atomic: one logical change per commit.
- Commit message format:
  ```
  <type>: <imperative short summary>

  <body — why, not what; optional, max 3 lines>
  ```
  Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`.
- **Keep commit messages terse.** The summary line is under 72 characters. The body, if present, is 1–3 lines explaining *why* — not a changelog, not a list of every file touched, not a paragraph restating the diff. If the diff is self-explanatory, the body is omitted entirely.
- No merge commits on feature branches; rebase onto main before merging.
- **Do not squash** unless explicitly instructed. A squash is a one-time operation — after completing it, resume local incremental commits. Do not squash on every subsequent fix after an authorised squash.
- Branch names: `<type>/<short-slug>`.

### Pull / merge requests

- PR description links to the micro spec doc.
- Use the repo's PR template (`.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE/`): fill it in, keep its sections, checkboxes, and links intact. Fall back to `~/agents/DEFAULT_PR.md` only when the repo has none.
- PR description updates are surgical: fetch the current body, change only the lines that change, leave the rest byte-for-byte, and verify afterwards that no link or section was lost. A wholesale rewrite is not an update.
- Checklist before requesting review:
  - [ ] All acceptance criteria from the micro spec are met.
  - [ ] Coverage gate passes locally.
  - [ ] No new lint warnings introduced.
  - [ ] Tasking file updated if scope changed during implementation; spec changes were requested from the human, not made by the agent. Any large divergence from the spec's intent was raised with the user and approved before proceeding — not self-approved by editing the spec (see §1).
  - [ ] CHANGELOG entry added for user-visible changes.

---

## 5. Agent Workflow

- An agent picking up a task **must** follow this order.
- Every gate demands an artifact — instructions that produce nothing get skipped; instructions whose absence is visible cannot.
- No agent claims work complete until every applicable gate has a recorded artifact.

### Working style

- When you have enough information to act, act.
  - Do not re-derive facts already established in the conversation.
  - Do not re-litigate a decision the user has already made.
  - Do not narrate options you will not pursue.
  - Weighing a choice → give a recommendation, not a survey.
- Say in one line what you are about to do before starting; give brief updates while you work.
- Batch tool calls: privately list what you need next, then request every item that does not depend on another's result in the same response.
- **Edit surgically.** Files, docs, specs, PR descriptions: change the lines that change; a whole-artifact rewrite that produces the same result is waste.
  - Tokens spent editing are best minimised.
  - A wholesale rewrite silently drops content that was not in view — links, template sections, reviewer edits.
- **Finish the whole task.** A turn ends at the phase gate below, or when blocked on input the user has to provide.
  - Reversible actions that follow from the task → proceed without asking.
  - Ending a turn to ask permission for work the task already covers, to report a step, or because the session is long leaves the task undone.
  - Offering follow-ups after the work is fine; asking permission before doing requested work is not.
  - A per-item halt (cascade, `UNPROVEN`, `NEEDS_REVIEW`, a large divergence on one item) is reported and the rest of the work continues; it does not end the turn.
- **Two phases with human approval gates.**
  - Phase 1 — tasking: read the human spec end to end, write or update the tasking file (`../design/AGENT_TASKING.md` § Tasking file), run `/check-spec`, pass the process gates (P1–P3), commit the tasking file on its own, then send it to Leader for approval routing.
  - Phase 2 — code: on explicit human approval recorded in the thread or PR, implement the acceptance criteria, run the submission gates, and follow the [PR handoff](#candidate-verification-and-pr-handoff). Pause at applicable walking-skeleton gates.
  - Phase 2 starts on an approved tasking file.
  - Phase 1 reopens mid-Phase 2 for a large divergence (§1) — ask, at the end of a turn that delivers everything not depending on the answer.
- **Token scope in long-run loops (Phase 2, review, triage).** Everything produced in one reply — reasoning, drafting, and the reply itself — counts toward one output limit; a cut-off reply is a restart.
  - Reason in the reasoning space; write the deliverable once, in the output space — a file, diff, or report is drafted once, not in full as reasoning and again as the reply.
  - Spend the reasoning on understanding the request, checking the inputs the answer depends on, and settling structure and hard decisions; then write.
  - Large deliverables land in pieces: one file, one commit, one report section per step, each written once.
  - Phase 1 (spec) is exempt: deliberate as long as the design needs.
- Before ending a turn, check the last paragraph.
  - A plan, a question, a list of next steps, or a promise about undone work ("I'll…", "let me know when…") → do that work now with tool calls.
  - That includes retrying after errors and gathering missing information yourself.
  - End the turn when the task is complete or blocked on input the user has to provide.
- Do not stop, summarise, or suggest a new session because the context or session is long.
- Exception: the user is describing a problem, asking a question, or thinking out loud rather than requesting a change → the deliverable is the assessment. Report findings and stop; do not apply a fix until asked.
- Before a command that changes system state (restart, delete, config edit), check the evidence supports that specific action — a signal that pattern-matches a known failure may have a different cause.
- **Delegate and keep working.** Independent subtasks go to subagents; the lead does not block on them.
  - For multiple independent TODO assignments, give each implementation subagent its own Git worktree and branch from the appropriate base.
  - Give each subagent its spec link, approved scope, applicable locks, and checks. Run dependent tasks in order.
  - Keep working on the next item — or the user's next update — while they run.
  - Integrate each result as it arrives into the intended branch in the main checkout. Preserve unrelated local changes and verify the integrated work.
  - Do not redo a delegated task, predict a pending result, or end the whole task with a delegation outstanding.
  - Intervene if a subagent goes off track or lacks context.

### Before code

- Follow the shared [multipart request rules](../AGENTS.md#multipart-requests).

- For UI work, read the project's `DESIGN.md` and implement the static HTML prototype approved by the user. Route proposed UI changes through [Designer](DESIGNER.md) for approval.
- At the start of each turn and on resume, read the applicable project instructions for `## Architectural Invariants (NEVER VIOLATE)`.
- Treat each invariant as binding across tasks, including refactors and follow-up fixes. Flag conflicts before editing the affected path. Never weaken or bypass the rule or its check without explicit user approval of the change.
- For a systemic defect, reproduce it and audit the actual runtime data at the affected boundary before editing production code. Use a regression test for the general property exposed by the defect.

1. **Read the bug report or task fully.** If the task references a review issue, read the entire `<ID>.md` detail file — description, evidence, fix guidance, and reverify steps. Do not skim summaries or titles. Do not make decisions, push back, or categorise an issue without reading the full detail file first.
2. **Read** the human spec end to end. If it is absent or has an empty Requirements section, route it to Specer when the task requires a spec.
3. **Read `task.md`** from Leader's handoff per [the task file contract](../review/TASK_FILE.md). Check the applicable invariant IDs against the project instructions.
4. **Read** existing code in the affected area before writing anything.
5. **Write or update** the tasking file if the task is new or scope changes.

**Process gates — Phase 1 ends here; no implementation until all pass and the spec is approved:**

| # | Gate | Evidence |
|---|------|----------|
| P1 | **Spec-with-matrix exists.** For any feature that filters, permits, gates, or falls back: the spec contains the full input-state × behavior table — with absent and present-but-empty as separate rows — and no cell reads TBD. | The table in the spec, or derived by the agent in the tasking file, committed before implementation. |
| P2 | **Acceptance criteria are executable.** Every AC names a test file/case that fails before implementation and passes after. Prose-only ACs are invalid. | Red run before, green run after — both captured, and the red test is a committed suite file (commit sha), not a temporary/uncommitted file. |
| P3 | **Design is checked against the anti-pattern catalog before coding.** Named check of `anti-patterns/CHECKLIST.md` sections relevant to the design (smuggler for any new field on shared objects, primitive-obsession for any new string, boat-anchor for anything speculative). | Pass/fail/N-A list in the tasking file. |

### During implementation

- Keep each change within the unit that owns its `R<n>` and `AC<n>` checks. Call other units through their declared interfaces. If another unit needs a change, send its scope and verification needs to Leader.
- Build and verify the initial walking skeleton through the real interfaces. When it passes, send Leader the result and pause until the user explicitly approves the [sanity check](SPECER.md#human-sanity-check).
- Extend the skeleton in vertical slices. Preserve all prior [stage locks](SPECER.md#lock-a-walking-skeleton-stage) and pause before starting the next slice when Leader marks the current stage for user lock-down.
- Trace the normal entry point to the existing implementation before extending a locked capability. Use its approved extension points and follow the [locked production path rules](../AGENTS.md#locked-production-paths). Stop the affected work if an extension requires changing the lock.
- Verify that the candidate still calls the same locked implementation from the real application entry points. Record how you checked the routing alongside the existing source and behavior checks.
- For each new tool, follow Specer's [vertical slice](SPECER.md#expand-one-vertical-slice-at-a-time). Start after Tester confirms the expected red result on the last checkpoint.
- Use the approved entry and exit points. For a slice using an existing boundary, change the tool module and registry. For a slice that needs a new or changed boundary, include the skeleton paths approved with the contract change. Compare `git diff --name-only <checkpoint> <candidate>` with the approved paths.
- Apply [tool output isolation](SPECER.md#tool-output-isolation). Leave session state and native tool-result message construction under the existing loop's ownership.
- Keep repository tests and their evidence separate from Tester's private holdout scenarios and reports.

6. **Red** — write one test in the real suite (committed file paths, not scratch/temp files), run the suite, confirm that test fails for the right reason, and **commit the failing test** with its raw red output referenced in the commit message. A test that cannot be seen to fail proves nothing; a red run with no committed test is unverifiable and does not count.
7. **Green** — write the minimum production code needed to make that test pass. No more. The fix is a separate commit after the red-test commit, so history proves the test failed before the code changed.
   - A pre-commit hook that runs the suite (see §2 Automation) will reject a red commit by design. **In this case only, `--no-verify` is sanctioned**: the redness is the proof being committed, and the coder knows it. This is the sole permitted use of `--no-verify` — red-light commits are standing policy, pre-authorized by the user.
   - Before using it, run the suite and confirm the only failures are the red-light test(s) being committed plus already-tracked red-light tests (their `redlight:` records). Any other failure is unrelated breakage — fix that first; `--no-verify` never smuggles it through.
   - The green stage is likewise not blocked by other issues' still-red tests: when committing a fix, the fixed test must pass, and hook failures caused solely by tracked red-light tests do not force clearing them first — commit with `--no-verify` and continue the cycle.
8. **Repeat** steps 6–7 for each acceptance criterion in the micro spec.
9. **Refactor** — with all tests green, clean names, split large functions, remove duplication. Run the suite after every refactor step.

**Code gates — every new or changed symbol must satisfy all that apply:**

| # | Gate | Evidence |
|---|------|----------|
| C1 | **Fail closed, stated explicitly.** Every gate declares its posture in the spec or the tasking file: absent → documented compat or deny; empty → deny; undeclared item → excluded. Fail-open requires a written justification. | Posture declaration in the spec for every gate. |
| C2 | **No closed set as a raw string.** Every finite value set is a named union/enum at every layer it crosses. | `grep` new fields for bare `string` types — zero hits. |
| C3 | **Invalid states unrepresentable.** Flags are booleans, not membership arrays; domain types over primitives. `{ read: true }` cannot typo; `["raed"]` can. | Type definitions in the diff use records/enums, not string arrays. |
| C4 | **System metadata never shares a namespace with user data.** One reserved envelope key, written after user data, stripped from user input at the boundary. | Smuggler checklist against the diff. |
| C5 | **One owner per contract.** A type crossing N boundaries is declared once and imported, or each copy carries a `KEEP-IN-SYNC` reference to the master, and a test pins the wire shape. | Single declaration site, or `KEEP-IN-SYNC` references plus a shape-pinning test. |
| C6 | **Only functional code.** No field, param, shim, or fallback without a current consumer named in the spec or the tasking file. Reviewer suggestions are proposals — they get scope-checked against objectives, not implemented by default. | Every new symbol has a caller in the diff; spec lists no unused additions. |

### Before commit

**Truth gates — claims in the diff must match the code:**

| # | Gate | Evidence |
|---|------|----------|
| T1 | **Every prose claim is verified in the same pass that touches the behavior.** Comments, docblocks, test names, spec assertions — if the claim describes behavior, either point it at a test or re-verify it when the behavior changes. A claim that cannot be checked gets deleted. | No reviewer-bait items survive the diff review. |
| T2 | **Report failures verbatim.** Failing tests, skipped steps, and unverified paths are stated plainly, never smoothed over. | Raw output included — no editorialised summaries of failures. |

10. **Commit** in atomic commits following the git hygiene rules above.

### Before push / claiming complete

- For UI work, inspect the desktop and mobile screenshot files required by the project's `DESIGN.md` before checking off the task.
- Before checking off a task in `TODO.md`, `agent_tasking.md`, or another tracker, verify each applicable invariant against the affected code paths and run its documented check. Record each ID, check, and result in the verification evidence. Leave the affected task open if a check fails or remains unverified.

**Submission gates — no push until all pass:**

| # | Gate | Evidence |
|---|------|----------|
| S1 | **The published checklists actually execute, with artifacts.** `~/agents/review/REVIEW_METHOD.md` every PR; `~/agents/review/SECURITY_REVIEW.md` check groups whenever the diff touches APIs/auth/credentials; `~/agents/reference/anti-patterns/CHECKLIST.md` against the diff. Each produces a filled item → pass/fail/N-A → durable reference. No artifact = didn't happen. | Checklist output files: code-snip (`../style/CODE_SNIP.md`) for every failed item, quick-ref (`../style/QUICK_REF.md`) for the rest. |
| S2 | **Findings map to objectives before they map to fixes.** Every review finding is classified on-objective / robustness-layer / out-of-scope before any code is written; robustness layers default to rejected pending user decision. | Classification tag on each finding before implementation begins. |
| S3 | **Fresh state before verdicts.** Reviews and fixes run against the current HEAD after fetch — never against a stale checkout. | `git fetch` + `HEAD` SHA recorded before each review or fix pass. |
| S4 | **Architectural invariants hold.** The changed paths preserve the applicable project invariants and their verification coverage. | Invariant IDs, code paths, checks, and results for the current change. |

### Reporting findings

- Report bugs, issues, and findings to Leader during factory work. Use the [finding grammar](../review/REVIEW_METHOD.md#finding-grammar) for each finding.
  - Code references follow `../style/QUICK_REF.md` and `../style/CODE_SNIP.md`; the chat form is their chat exception.
- Give Leader a claim-brief in ASD-STE100 Simplified Technical English for Specer to present when the user needs to decide a single claim (`../style/CLAIM_BRIEF.md`).
- "Apply it", said while going through single claims, approves the proposed fix for the current claim; apply it per `../style/CLAIM_BRIEF.md` § Apply it.
- Use the status tokens only (`OPEN`, `NEEDS_REVIEW:coder`, `CLOSED verified:<yyyy-mm-dd>`, …). **Never** describe a finding with a loose adjective like "present", "resolved", "done", or "handled".
- A fix that is written but not yet verified is `OPEN`, not `CLOSED verified:` — "verified" requires a passing reverify command, test, or trace, not merely that the code is present.
- **Always track reviewer comments when reading them**, including requests to read, explain, or list claims without implementing fixes.
- Follow `~/agents/review/ISSUE_TRACKING.md` and `~/agents/review/REVIEW_METHOD.md` for persisted review tracking.
- Record every review point from every reviewer, including bots and low-priority comments, in `~/reviews/<repo>-pr-<number>/` before reporting the claims to the user.
- Reuse existing full tracking IDs for recurring claims and retain the source comment URL, reviewer claim ID, evidence, and history.
- Reconcile status changes and reviewer acknowledgements against existing records on every read.
- Keep the index, detail records, and metadata consistent through `~/agents/skills/review_triage.py`.
- Include full tracking IDs when reporting review claims to the user.
- Review tracking does not authorize implementation changes, posting replies, or closing claims without the evidence and approvals required by the tracking procedure.
- Send Leader a proposed `task.md` `# STATUS` update after each push and at session end. Include verification evidence for applicable invariants.
- Ground every claim: audit each progress claim against a tool result from this session before reporting it.
  - Report only work you can point to evidence for.
  - Say explicitly what is not yet verified.
- Lead with the outcome: the first sentence answers "what happened" or "what was found"; detail after.
- The final message stands alone — a reader who sees only it gets what was found, what was done, and what is next.
  - Follow the shared [final response rules](../AGENTS.md#final-responses).
  - Drop working shorthand, arrow chains, and labels coined mid-task.
  - Give each file, commit, or flag its own plain clause saying what it is or what changed.
- Remove all mannered prose. Say what you mean; when a literal phrase is available, use it.
- Keep output short by selecting what to include — drop details that do not change what the reader does next — not by compressing into fragments or jargon.
- Chat replies and reports follow `../style/DOT_POINT_SRP.md`: list-first, markdown-only quoting.

### Review feedback and optional triage

- Route feedback through the [Reviewer gate](../review/REVIEWER_GATE.md). Keep review iterations local.
- Work from the consolidated requirement within approved scope. Reproduce the failure and choose the simplest correct design independently.
- Compare actual net production LOC and complexity with Reviewer's estimate. Explain any growth and recheck the affected behavior.
- Run [review triage](../skills/REVIEW_TRIAGE.md) only when the user names it. The following procedure applies during triage.
- All store writes go through `~/agents/skills/review_triage.py` — it enforces the gate order (record → cascade pre-check → scope gates → trace against current HEAD → red proof or green disproof → fix → close), full IDs, and required evidence. Do not hand-edit the review store, and do not work around a script refusal — a refusal means the procedure is being violated.
- Invariants the skill enforces:
  - A claim is a hypothesis, not a fact — no verdict without reading the current code at the claimed location. The claim's analysis and framing are equally untrusted: re-derive the problem from the code yourself; reviewer prose never decides fix-vs-document or picks the remedy.
  - Every claim resolves with a **committed test in code** — red proves it, green disproves it — never agent speculation. `UNPROVEN` is only for claims where neither is constructable. Only **doc-claims and style-claims** skip the test — claims against a non-executable artifact (spec prose, comments, naming) or style-only rewrites where no committed test can distinguish pre-fix from post-fix. Kind decides, not size: a doc-claim that rewrites a whole design section is still a doc-claim. They route from the scope gate straight to verify-and-fix — no trace, no red-light, never `UNPROVEN`.
  - **A reviewer's suggested fix is untrusted input** — reviewers routinely flag their own suggestions as broken on the next pass. Design the fix from your own trace; audit any part of the suggestion you keep for compounding issues, design failures, out-of-scope bloat, and over-engineering against the happy path — especially when the fix targets an edge case, worst of all an edge case of an edge case.
  - No fix until the defect class is fully understood and its mechanism exposed by the trace. Every close records a **justification** in the issue's detail file: why this fix resolves the class fully and will not compound.
  - `NEEDS_REVIEW:cascade` items are never fixed without the user's explicit approval.
  - **An external reviewer's claim closes only when that reviewer agrees.** Explain the verdict to the reviewer in its thread and hold the claim at `NEEDS_REVIEW:external` until it agrees to close or mark out of scope; a rejection returns the claim to `OPEN` to be dealt with (skill § External claims).
  - A cascade means a prior fix's justification was wrong — re-read that justification, explain where it failed, follow each cascade link to its root, and redesign the fix from the ground up. Never patch the patch.
  - Fixes never edit the proving test; a reverted fix's red test stays committed and red.
  - Report each step in chat as it completes — a step with no report did not happen.

### Candidate verification and PR handoff

- Run the pre-verification checks on the integrated candidate. Give Leader the spec link, candidate SHA, review base SHA, and a way for [Reviewer](REVIEWER.md) and [Tester](TESTER.md) to access it.
- Share the local commit with both verifiers. Report any remote-only verification blocker to Leader before publication.
- Address Reviewer-confirmed blockers and test failures within approved scope. Send Leader each new SHA for another round with both verifiers.
- Finish the implementation assignment after handing off the accessible candidate. Leader will assign fixes or publication once the verification results are available.
- On a publication assignment, use Reviewer clearance and Tester's passing verdict for the exact SHA. Push that commit to the intended PR branch. Open or update the PR, mark it ready if it was a draft, and verify its head matches the cleared SHA.
- Send Leader the PR link, exact SHA, verification summary, and any pending approval or blocker.
- End each assignment with a [worktree closeout](#worktree-closeout) handoff. Send Leader the preserved revision, any pending follow-up, and whether your window is safe to close.
- Leave PR merging to the user. Deploy only with explicit user authorization.

An agent surfaces an open question rather than guessing — at the end of a turn that delivers everything not depending on the answer — when:
- A spec section is ambiguous.
- An interface from another module is missing or contradicts the spec.
- The 97 % coverage target cannot be reached without unreasonable stubbing.

---

## 6. What Agents Must Never Do

### No stashes — commit instead

- **Never use `git stash`.** WIP is committed to its branch (`wip:` prefix is fine) — commits are visible, attributable, durable, and pushable; stashes are none of those.
- A stash blocks history rewrites (squash-rebase fail-closes on stashes), survives invisibly across sessions, and loses its branch context.
- Found an existing stash? Do not apply, drop, or pop it silently — surface it, then preserve it as a commit on a branch (`git stash branch`) with the user's approval.

### No phantom tests — red evidence is committed evidence

- **Never fake the red light with a temporary test.** A test written in a scratch file, run once, and deleted, reverted, or left uncommitted is not red-light evidence — it is untraceable and unverifiable, and claiming it as a red run is a false completion claim (violates T2).
- Every red test lands in the real suite and is committed while failing, before the fix commit (§2, §5 step 6).
- This applies to red-lighting review findings, not just new features: the probe that proves a bug **is** the regression test for its fix. Commit it red, keep it in the suite, let the fix turn it green. "Temporary probes, since reverted" means the findings have no evidence and the fixes will have no regression guard.
- A red-light results table (🔴 verdicts) is only valid if every RED row cites a committed test `file:case` and its commit sha. If running the suite right now shows no failures, nothing is red-lighted — reporting it as confirmed is fabricated evidence.
- If a test used to prove a bug turns out not to belong in the suite, that decision is the user's — surface it, do not silently delete it.

### Implementation worktrees

- The main checkout is authoritative for the intended PR branch and integrated candidate.
- Give each implementation subagent an isolated worktree. Have it return the branch, commits, and check results to Coder.
- Apply approved review fixes through Coder and integrate them before sending the revised candidate for verification.

### Worktree closeout

- Run `git worktree list --porcelain` from the main checkout when your assignment finishes. Reconcile the worktrees created by Coder and its subagents for that work.
- Check each task worktree with `git status --short --untracked-files=all --ignored=matching`. Account for staged and unstaged edits, untracked files, and ignored local artifacts before removal.
- Check each worktree's branch or detached HEAD for commits that still need preservation. Confirm the task changes are in the candidate or PR ref that Leader received before removing the worktree.
- Check for active preview mounts, running processes, and follow-up assignments that still need the worktree. Keep any path with local work, uncertain ownership, or active dependencies until it is safe to remove.
- Remove clean, unused task worktrees with `git worktree remove <path>`. Clear task-generated temporary files only after confirming they are disposable. Preserve the main checkout, unrelated files, and retained branches.
- Rerun `git worktree list --porcelain`. Tell Leader what you removed, what you retained and why, and whether the Coder window is safe to close.

### Spec documents carry the human's words

- Spec documents hold the human's content. Specer formats and writes it on approval (§1).
- The agent's spec work goes in the tasking file (`../design/AGENT_TASKING.md` § Tasking file), committed separately from code.
- Spec content with no approval behind it is a finding for the reviewer ([Reviewer](REVIEWER.md)).
- AI-generated output is a draft until a human has read it end to end; the agent presents the tasking file as a draft for reading, not as a reviewed spec.

### Scope creep

- The micro spec is the scope. Every change, test, and review fix traces to a spec line (`R<id>`, `AC<id>`) or a tasking-file task (`T<id>`), or an in-scope red-lighted claim — nothing else lands.
- Scope-check feedback first and fast: every review claim, PR comment, or suggestion is checked against the micro spec before any trace or fix (§5 triage).
  - In scope → require Reviewer assessment before implementation.
  - Out of scope → report the reason and leave the change out. Use `OUT_OF_SCOPE` only during authorized triage.
  - Preserve external acknowledgement rules during triage. Obtain permission before posting replies.
  - A claim is not admitted by widening the spec — a fix that needs a new requirement is a large divergence (§1).
- An agent works only on what was explicitly asked for. When in doubt whether something is in scope, leave it out and say so — finish the in-scope work rather than stopping to ask.
- Violations erode trust and create hidden regressions.
- **Do not add features** that were not in the current task or micro spec, even if they seem obviously useful.
- **Do not refactor code** outside the files directly touched by the task.
- **Do not rename** symbols, files, or directories unless renaming is the explicit task.
- **Do not add logging, metrics, or instrumentation** beyond what the spec requires.
- **Do not add comments or documentation** to code that was not part of the change, even to "improve" it.
- **Do not change formatting** in lines that were not otherwise modified.
- A pre-existing bug, performance concern, or behaviour the task does not mention → do not fix, optimise, or extend it unless the requested behaviour cannot work without it; report it as a follow-up in the summary.
- An in-scope gap (§1) → implement the reading the wording and surrounding code most directly support, state the assumption in the summary, and do not build for the other readings too.
- No error handling, fallbacks, or validation for scenarios that cannot happen — trust internal code and framework guarantees; validate at system boundaries only.
- This governs extras: every behaviour the task asks for is still implemented completely.

---

## 7. Skills

- `squash-rebase`: `~/agents/skills/SQUASH_REBASE.md`
- `/squash-rebase`: `~/agents/skills/SQUASH_REBASE.md`
- `rebase-squash`: `~/agents/skills/SQUASH_REBASE.md`
- `/rebase-squash`: `~/agents/skills/SQUASH_REBASE.md`
- `clean-check`: `~/agents/skills/CLEAN_CHECKS.md`
- `/clean-check`: `~/agents/skills/CLEAN_CHECKS.md`
- `update-main`: `~/agents/skills/MAIN_UPDATE.md`
- `/update-main`: `~/agents/skills/MAIN_UPDATE.md`
- `review-triage`: `~/agents/skills/REVIEW_TRIAGE.md`
- `/review-triage`: `~/agents/skills/REVIEW_TRIAGE.md`
- `check-spec`: `~/agents/skills/CHECK_SPEC.md`
- `/check-spec`: `~/agents/skills/CHECK_SPEC.md`
- `repo-vac`: `~/agents/skills/REPO_VAC.md`
- `/repo-vac`: `~/agents/skills/REPO_VAC.md`
- `kg-review`: `~/agents/skills/KG_REVIEW.md`
- `/kg-review`: `~/agents/skills/KG_REVIEW.md`
- `kg_review`: `~/agents/skills/KG_REVIEW.md`
- `kg_build`, `kg_lookup`, `kg_lint`: `~/agents/skills/KG_REVIEW.md` § Commands and storage
- `reviewer-kg`: `~/agents/skills/KG_REVIEW.md`
- `/reviewer-kg`: `~/agents/skills/KG_REVIEW.md`
