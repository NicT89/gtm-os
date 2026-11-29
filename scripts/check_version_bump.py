#!/usr/bin/env python3
"""Fail when a branch's VERSION is not strictly greater than the base branch's.

Why this exists (2026-11-28): two sessions opened release PRs from the same `main`
and both took 1.17.1. The second one to merge would have fired a release for a
version that already existed, and the first one's fix sat unshipped under a
colliding number until it was rebased and renumbered by hand. `check_version_sync.py`
could not see it: both files agreed with each other, they just agreed with a number
`main` already had.

Every change lands through a PR and every PR bumps VERSION (CLAUDE.md, "Shipping a
change"), so the rule is simple: the PR's VERSION must be greater than the base's.

Usage:
    python3 scripts/check_version_bump.py --base origin/main
    python3 scripts/check_version_bump.py --base-version 1.17.2
    python3 scripts/check_version_bump.py --base origin/main --head-version 1.18.0

Exit codes: 0 pass, 1 fail, 2 usage error (bad version string, unreadable base).
JSON on stdout so the result is loggable.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = REPO_ROOT / "VERSION"
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def parse_version(text):
    """Return a (major, minor, patch) tuple, or None when the text is not x.y.z."""
    match = VERSION_RE.match(text.strip())
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def compare(head_text, base_text):
    """Return a result dict for a head VERSION against a base VERSION.

    `ok` is True only when both parse and head is strictly greater than base.
    """
    head = parse_version(head_text)
    base = parse_version(base_text)
    result = {"head": head_text.strip(), "base": base_text.strip(), "ok": False, "problem": None}
    if head is None:
        result["problem"] = "head VERSION is not x.y.z"
    elif base is None:
        result["problem"] = "base VERSION is not x.y.z"
    elif head == base:
        result["problem"] = (
            "VERSION equals the base branch's. Another PR may have taken this number "
            "while the branch sat; rebase onto the base and take the next one."
        )
    elif head < base:
        result["problem"] = "VERSION is lower than the base branch's; the branch is behind."
    else:
        result["ok"] = True
    return result


def read_base_version(ref):
    """Read VERSION from a git ref. Raises RuntimeError when git cannot show it."""
    proc = subprocess.run(
        ["git", "show", f"{ref}:VERSION"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"cannot read VERSION from {ref}")
    return proc.stdout


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--base", help="git ref to read the base VERSION from, e.g. origin/main")
    source.add_argument("--base-version", help="base VERSION given directly (tests, offline use)")
    parser.add_argument("--head-version", help="head VERSION given directly; default reads ./VERSION")
    args = parser.parse_args(argv)

    try:
        base_text = args.base_version if args.base_version else read_base_version(args.base)
    except RuntimeError as exc:
        print(json.dumps({"ok": False, "problem": str(exc)}))
        return 2
    # `is not None`, not truthiness: an explicitly empty --head-version must reach the
    # parser and fail, never fall back to the repo file and pass on its contents.
    head_text = args.head_version if args.head_version is not None else VERSION_FILE.read_text(encoding="utf-8")

    result = compare(head_text, base_text)
    print(json.dumps(result))
    if result["ok"]:
        return 0
    if result["problem"].endswith("not x.y.z"):
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
