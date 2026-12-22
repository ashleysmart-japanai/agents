#!/usr/bin/env python3
"""Open named Codex worker windows inside a team's tmux session."""

import argparse
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from uuid import UUID


GUIDES = Path(__file__).resolve().parents[3] / "factory"
ROLES = ("designer", "reviewer", "tester", "coder")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--team", required=True, help="Team slug used in session names")
    parser.add_argument("--task-slug", help="Optional task slug used in session names")
    parser.add_argument(
        "--repo", required=True, type=Path, help="Main project checkout"
    )
    parser.add_argument(
        "--todo", default="TODO.md", help="TODO path relative to the checkout"
    )
    parser.add_argument(
        "--entry", default=[], action="append", help="Approved TODO entry, repeatable"
    )
    parser.add_argument(
        "--role",
        required=True,
        choices=ROLES,
        action="append",
        help="Persona to launch, repeatable",
    )
    parser.add_argument(
        "--resume", type=UUID, help="Reopen the specified existing worker Codex session"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Print commands without opening windows"
    )
    args = parser.parse_args()

    if args.resume and len(set(args.role)) != 1:
        parser.error("--resume requires one --role")

    for option, slug in (("--team", args.team), ("--task-slug", args.task_slug)):
        if slug is not None and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            parser.error(
                f"{option} must use lowercase letters, numbers, and single hyphens"
            )
    args.repo = args.repo.expanduser().resolve()
    if not args.repo.is_dir():
        parser.error("--repo must identify an existing project directory")
    args.todo = (args.repo / args.todo).resolve()
    if args.entry and (
        not args.todo.is_relative_to(args.repo) or not args.todo.is_file()
    ):
        parser.error("--todo must identify a file inside --repo")
    if any(not entry.strip() for entry in args.entry):
        parser.error("--entry must contain an approved TODO entry")
    return args


def session_name(args, role):
    name = f"{args.team}-{role}"
    return f"{name}-{args.task_slug}" if args.task_slug else name


def initial_prompt(role, guide, args):
    name = session_name(args, role)
    leader = f"{args.team}-leader"
    instructions = [
        f"You are {role.title()} for team {args.team} in {args.repo.name}.",
        f"First, set and verify your own Codex session title as {name} using the session-title tool. "
        f"If you cannot confirm that Codex title, ask the operator to run `/rename {name}` in this window "
        "and wait before sending readiness or taking work.",
        f"Read the factory role instructions at {guide} before acting.",
    ]
    if role == "designer":
        instructions.append(
            f"Wait for {leader} to send the design brief. Deliver the served preview to Leader for Specer's approval handoff."
        )
    elif role == "coder":
        instructions.append(
            f"Wait for {leader} to send the implementation assignment to this named session."
        )
    elif role == "reviewer":
        instructions.append(
            f"Wait for {leader} to send the spec link, review base SHA, and pinned candidate SHA before reviewing."
        )
    else:
        instructions.append(
            f"Wait for {leader} to send a private baseline assignment or pinned candidate. "
            "This shared tmux window is for coordination and sanitized results. Run holdouts on the isolated "
            "evaluation worker through an approved private handoff. Keep private commands, inputs, and raw "
            "results off this window. Report incomplete verification if the isolated worker is unavailable."
        )
    instructions.append(
        f"After verifying your title, send a brief readiness acknowledgment to {leader} with "
        f"built-in Codex messaging (`codex queue --thread {leader} --resume --message ...`). "
        "Report delivery failures and keep the message pending. Use tmux only for window lifecycle and inspection. "
        "End the turn and wait for a separate assignment."
    )
    return "\n\n".join(instructions)


def window_command(role, args, codex):
    guide = GUIDES / f"{role.upper()}.md"
    if not guide.is_file():
        raise ValueError(f"missing role guide: {guide}")
    if args.resume:
        invocation = [codex, "resume", "--cd", str(args.repo), "--", str(args.resume)]
    else:
        invocation = [codex, "--cd", str(args.repo), "--"]
    invocation.append(initial_prompt(role, guide, args))
    return [
        "tmux",
        "new-window",
        "-d",
        "-P",
        "-F",
        "#{window_id}",
        "-t",
        f"={args.team}-leader:",
        "-n",
        session_name(args, role),
        "-c",
        str(args.repo),
        "/bin/bash",
        "-c",
        'exec "$@"',
        "bash",
        *invocation,
    ]


def main():
    args = parse_args()
    codex = shutil.which("codex")
    if not codex or not shutil.which("tmux"):
        print("Codex CLI and tmux are required on PATH.", file=sys.stderr)
        return 2

    try:
        roles = list(dict.fromkeys(args.role))
        windows = [
            (session_name(args, role), window_command(role, args, codex))
            for role in roles
        ]
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2

    if args.dry_run:
        for title, command in windows:
            print(f"{title}\n{shlex.join(command)}\n")
        return 0

    listed = subprocess.run(
        ["tmux", "list-windows", "-t", f"={args.team}-leader", "-F", "#{window_name}"],
        capture_output=True,
        text=True,
    )
    if listed.returncode:
        print(
            f"Could not find team session. Run factory/start.sh {args.team}. {listed.stderr.strip()}",
            file=sys.stderr,
        )
        return 2
    existing = set(listed.stdout.splitlines())

    failed = False
    for title, command in windows:
        if title in existing:
            print(f"Using existing window: {title}.")
            continue
        try:
            opened = subprocess.run(command, check=True, capture_output=True, text=True)
            window_id = opened.stdout.strip()
            verified = subprocess.run(
                [
                    "tmux",
                    "display-message",
                    "-p",
                    "-t",
                    window_id,
                    "#{session_name}:#{window_name}",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            if verified.stdout.strip() != f"{args.team}-leader:{title}":
                raise ValueError(
                    "could not verify the worker in the requested team session"
                )
            print(f"Opened tmux window: {title}.", flush=True)
        except subprocess.CalledProcessError as error:
            print(f"Could not open {title}: {error.stderr.strip()}", file=sys.stderr)
            failed = True
        except ValueError as error:
            print(f"Could not open {title}: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
