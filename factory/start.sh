#!/bin/bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 || ! $1 =~ ^[a-z0-9]+(-[a-z0-9]+)*$ || ( $# -eq 2 && $2 != --detach ) ]]; then
    printf 'Usage: %s <team> [--detach]\n' "$0" >&2
    exit 2
fi

team=$1
name="${team}-leader"
factory_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)

if ! command -v tmux >/dev/null; then
    printf 'tmux is required to start %s.\n' "$name" >&2
    exit 1
fi

if ! tmux has-session -t "=$name" 2>/dev/null; then
    if ! codex_cli=$(command -v codex); then
        printf 'Codex CLI is required to start %s.\n' "$name" >&2
        exit 1
    fi
    printf -v prompt 'You are the factory Leader for team %s. First set and verify your Codex session title as %s. If you cannot confirm it, ask the operator to run `/rename %s` and wait. Read %s. Coordinate work and treat project files as read-only. Workers implement, test, review, and design. Use built-in Codex messaging to exact session names. Send human decisions to %s-specer. Dispatch runnable assignments when messages arrive, then end the model turn and keep the session available for replies.' \
        "$team" "$name" "$name" "$factory_dir/LEADER.md" "$team"

    tmux new-session -d -s "$name" -n "$name" -c "$PWD" /bin/bash -c 'exec "$@"' bash \
        "$codex_cli" --sandbox read-only --cd "$PWD" -- "$prompt"
fi

if [[ $# -eq 1 && -t 0 && -t 1 ]]; then
    if [[ -n ${TMUX:-} ]]; then
        exec tmux switch-client -t "=$name"
    fi
    exec tmux attach-session -t "=$name"
fi

printf 'Leader tmux session: %s\nAttach: tmux attach-session -t =%s\n' "$name" "$name"
