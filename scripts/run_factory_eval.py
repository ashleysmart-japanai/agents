#!/usr/bin/env python3
"""Run a private black-box evaluation and emit aggregate rubric scores."""

import argparse
import json
import math
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PUBLIC_LABEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}")


def positive_mapping(value):
    if not isinstance(value, dict) or not value:
        raise ValueError("expected a nonempty points mapping")
    if any(type(points) is not int or points <= 0 for points in value.values()):
        raise ValueError("points must be positive integers")
    return value


def read_rubric(private_dir):
    path = (private_dir / "rubric.json").resolve(strict=True)
    if not path.is_relative_to(private_dir):
        raise ValueError("rubric must stay in the private suite")
    rubric = json.loads(path.read_text(encoding="utf-8"))
    version = rubric["version"]
    weights = positive_mapping(rubric["weights"])
    scenarios = rubric["scenarios"]
    command = rubric["command"]
    if not PUBLIC_LABEL.fullmatch(version) or any(
        not PUBLIC_LABEL.fullmatch(name) for name in weights
    ):
        raise ValueError("invalid public rubric label")
    if sum(weights.values()) != 100:
        raise ValueError("weights must total 100")
    if not isinstance(scenarios, dict) or not scenarios:
        raise ValueError("expected at least one scenario")
    dimensions = set()
    for maximums in scenarios.values():
        dimensions.update(positive_mapping(maximums))
    if dimensions != weights.keys():
        raise ValueError("scenarios must cover exactly the rubric dimensions")
    if (
        not isinstance(command, list)
        or not command
        or any(not isinstance(part, str) or not part for part in command)
    ):
        raise ValueError("expected a command argument list")
    return version, weights, scenarios, command


def score(weights, scenarios, results):
    if not isinstance(results, dict) or results.keys() != scenarios.keys():
        raise ValueError("scenario results do not match the rubric")
    earned = dict.fromkeys(weights, 0)
    possible = dict.fromkeys(weights, 0)
    for scenario, maximums in scenarios.items():
        awards = results[scenario]
        if not isinstance(awards, dict) or awards.keys() != maximums.keys():
            raise ValueError("scenario dimensions do not match the rubric")
        for name, maximum in maximums.items():
            points = awards[name]
            if type(points) not in (int, float) or not 0 <= points <= maximum:
                raise ValueError("invalid awarded points")
            earned[name] += points
            possible[name] += maximum

    ratios = {name: earned[name] / possible[name] for name in weights}
    return {
        "overall_percent": round(
            sum(weights[name] * ratios[name] for name in weights), 2
        ),
        "dimensions": {
            name: {
                "weight_percent": weight,
                "score_percent": round(100 * ratios[name], 2),
            }
            for name, weight in weights.items()
        },
    }


def private_directory(path, candidate_repo):
    directory = path.resolve(strict=True)
    if not directory.is_dir():
        raise ValueError("suite path must be a directory")
    roots = [PROJECT_ROOT]
    if candidate_repo is not None:
        roots.append(candidate_repo.resolve(strict=True))
    if any(
        directory.is_relative_to(root) or root.is_relative_to(directory)
        for root in roots
    ):
        raise ValueError("private suite overlaps a checkout")
    return directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-dir", type=Path, required=True)
    parser.add_argument("--app-url", required=True)
    parser.add_argument(
        "--revision", required=True, help="Immutable deployed revision or build ID"
    )
    parser.add_argument(
        "--candidate-repo",
        type=Path,
        help="Reject private suite paths overlapping this checkout",
    )
    parser.add_argument(
        "--timeout", type=float, default=600, help="Suite deadline in seconds"
    )
    args = parser.parse_args()
    try:
        target = urlsplit(args.app_url)
        if (
            target.scheme not in ("http", "https")
            or not target.hostname
            or target.username is not None
        ):
            raise ValueError(
                "expected an HTTP(S) target URL without embedded credentials"
            )
        if (
            not PUBLIC_LABEL.fullmatch(args.revision)
            or not math.isfinite(args.timeout)
            or args.timeout <= 0
        ):
            raise ValueError("invalid public revision label or timeout")
        directory = private_directory(args.private_dir, args.candidate_repo)
        version, weights, scenarios, command = read_rubric(directory)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError):
        print(json.dumps({"status": "incomplete", "reason": "invalid_configuration"}))
        return 2

    report = {"revision": args.revision, "rubric_version": version}
    try:
        run = subprocess.run(
            command,
            cwd=directory,
            env={
                **os.environ,
                "FACTORY_EVAL_APP_URL": args.app_url,
                "FACTORY_EVAL_REVISION": args.revision,
            },
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=args.timeout,
        )
        report.update(score(weights, scenarios, json.loads(run.stdout)))
    except (OSError, ValueError, subprocess.SubprocessError):
        print(
            json.dumps(
                {
                    **report,
                    "status": "incomplete",
                    "reason": "suite_execution_or_result_error",
                }
            )
        )
        return 2

    print(json.dumps({**report, "status": "scored"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
