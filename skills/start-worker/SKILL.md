---
name: start-worker
description: Open or reuse named Codex worker windows inside an existing factory team tmux session. Use when Leader needs a Coder, Reviewer, Tester, or Designer.
---

# Start a factory worker

- Use from Leader when an approved assignment needs a worker. Choose the role, project checkout, and task slug if needed. Start only the roles the next action needs.

```bash
python3 ~/agents/skills/start-worker/scripts/start_worker.py \
  --team chat \
  --role coder \
  --task-slug clock \
  --repo /path/to/project
```

- The launcher opens or reuses `<team>-<persona>-<task>` inside `<team>-leader` and verifies the placement. Omit `--task-slug` for a team-wide worker. Repeat `--role` for several workers. `--dry-run` prints the launch commands without opening windows.
- Use `--resume <session-uuid>` with one role to reopen a finished worker for a new assignment that needs its prior context. Keep the original worker tag.
- Bootstrap the worker with its exact name and have it wait for Codex messages. Confirm the name and readiness before sending the approved task separately through [agent messaging](../start-factory/SKILL.md#agent-messaging). If the worker cannot set its own title, use the title tool on its confirmed thread ID or have the operator run `/rename <name>` in its window. Include Leader's exact reply name and confirm receipt. If delivery is blocked, report the error and pending handoff to Specer.
- Give Reviewer the spec link, review base SHA, and candidate SHA. Use Tester's tmux window for coordination and sanitized results. Run private holdouts only on the isolated evaluation worker.

## Close workers after their assignment

- Have the worker save its work or evidence, send the outcome and exact revision to Leader over the Codex socket, and say whether its window is safe to close. Include the session UUID in the handoff.
- Ask Coder to run [worktree closeout](../../factory/CODER.md#worktree-closeout) before its window closes. Retain anything needed for the next stage or still awaiting a preservation decision.
- On a completed handoff, Leader dispatches the next runnable action and closes the exact finished worker window. Verify it is gone. Keep workers open if they still have an active assignment or their work is unsaved.

```bash
tmux list-windows -t '=chat-leader' -F '#{window_name}'
tmux kill-window -t '=chat-leader:=chat-coder-clock'
```
