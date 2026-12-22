#!/bin/bash
set -euo pipefail

if [[ $# -ne 1 || ! $1 =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    printf 'Usage: %s <team> (lowercase letters, numbers, and hyphens)\n' "$0" >&2
    exit 2
fi

name="$1-leader"
if ! command -v tmux >/dev/null; then
    printf 'tmux is required to stop %s.\n' "$name" >&2
    exit 1
fi

if tmux has-session -t "=$name" 2>/dev/null; then
    tmux kill-session -t "=$name"
    printf 'Stopped factory tmux session and its windows: %s\n' "$name"
else
    printf 'Leader tmux session is not running: %s\n' "$name"
fi
