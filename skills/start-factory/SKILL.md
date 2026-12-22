---
name: start-factory
description: Start a factory Leader and launch named interactive Bash and Codex worker windows inside the same team tmux session.
---

# Start factory work

- Start when the user tells their existing Specer to set work running. From the project checkout, run `~/agents/factory/start.sh <team> --detach` to create or reuse the `<team>-leader` tmux session, then send approved work to Leader. Keep the existing Specer session as `<team>-specer` for decision routing.
- From an interactive terminal, `~/agents/factory/start.sh <team>` starts or reuses the session and attaches to it. Use `Ctrl-b w` to select a window. Run `~/agents/factory/stop.sh <team>` when asked to stop the team's tmux session and its windows.
- Leader coordinates with read-only Codex access. Use [start-worker](../start-worker/SKILL.md) to launch the roles needed for the next action in the team tmux session.
## Agent messaging

- Each persona sets and verifies its own Codex session title at startup or resume, before announcing readiness or taking work. Use `<team>-<persona>-<task>` with the task suffix optional. Use `<team>-specer` and `<team>-leader` for the standing sessions.
- Use Codex's session-title tool to set the title. Check the name in Codex session metadata. A matching tmux window title confirms where the process is running. If the Codex title cannot be confirmed, wait for the operator to set it with `/rename <name>`.
- Send assignments, acknowledgments, blockers, and results as Codex messages addressed to the exact destination session. Include the sender and reply session name in each handoff.
- Give each Codex session its exact factory name. On the same Codex host, address that name with the built-in `codex queue --thread chat-leader --resume --message '<approved TODO assignment>'` command. Confirm the destination session name before sending.
- Use tmux to start, find, and inspect windows. Keep agent messages out of tmux pane input and key-injection commands.
- Confirm dispatch with the transport receipt and the worker's acknowledgment. Let normal replies wake the destination session. End the model turn when no action is runnable. Use session metadata or a targeted transcript read only to diagnose a specific handoff failure.
- If delivery fails, record the pending handoff and report the Codex error. If acceptance is uncertain, confirm destination state before retrying. Leave the terminal input alone.
