#!/usr/bin/env python3
"""Fail when the repo names an Apollo connector tool that the live connector does not have.

Why this exists (2026-11-28): `skills/play-builder/references/standard-fields.md`,
`skills/provision-gtm-engine/SKILL.md` and `scripts/setup_status.py` all told the
operator to call a field-creation tool by name. The connector has never exposed it; the name
was written from an assumption and copied twice. A skill that names a tool that does
not exist stops at that step with a confusing failure, or worse, an agent improvises
around it.

Evidence and claim are separate files: the list of real tool names lives in
`references/apollo-tool-names.md`, refreshed from a live session, and this script scans
everything else for `apollo_*` tokens that are not in it. The list is never scanned as
a source of claims, so deleting a real tool from a skill cannot make the check pass.

Usage:
    python3 scripts/check_tool_names.py [--root PATH]

Exit codes: 0 pass, 1 unknown tool names found, 2 the names file is missing or empty.
JSON on stdout.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
NAMES_FILE = Path("references") / "apollo-tool-names.md"
TOKEN_RE = re.compile(r"\bapollo_[a-z][a-z0-9_]*\b")
SCAN_DIRS = ("skills", "references", "scripts")
SCAN_FILES = ("CLAUDE.md", "README.md", "SETUP.md", "AGENTS.md", "MAINTAINING.md")
SCAN_SUFFIXES = {".md", ".py", ".json", ".js", ".yaml", ".yml"}
# CHANGELOG is history and may name a tool that was later found not to exist.
SKIP_NAMES = {"CHANGELOG.md"}


def load_names(root):
    """Return (tools, not_tools) from the names file, each a set of identifiers.

    Both come from fenced code blocks: the first block is the tool list, the block
    under the "not" heading is the exception list.
    """
    text = (root / NAMES_FILE).read_text(encoding="utf-8")
    blocks = re.findall(r"```\n(.*?)```", text, re.S)
    if not blocks:
        return set(), set()
    tools = set(TOKEN_RE.findall(blocks[0]))
    not_tools = set()
    marker = "## Identifiers that look like tools and are not"
    if marker in text:
        after = text.split(marker, 1)[1]
        tail_blocks = re.findall(r"```\n(.*?)```", after, re.S)
        if tail_blocks:
            not_tools = set(TOKEN_RE.findall(tail_blocks[0]))
    return tools, not_tools


def files_to_scan(root):
    """Yield every file the check reads, never the names file itself."""
    names_path = (root / NAMES_FILE).resolve()
    for name in SCAN_FILES:
        path = root / name
        if path.exists():
            yield path
    for d in SCAN_DIRS:
        base = root / d
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix not in SCAN_SUFFIXES:
                continue
            if path.name in SKIP_NAMES or path.resolve() == names_path:
                continue
            yield path


def find_unknown(root):
    """Return a list of {file, line, token} for every unknown apollo_* token."""
    tools, not_tools = load_names(root)
    if not tools:
        return None
    known = tools | not_tools
    unknown = []
    for path in files_to_scan(root):
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for token in TOKEN_RE.findall(line):
                if token not in known:
                    unknown.append({"file": str(path.relative_to(root)), "line": lineno, "token": token})
    return unknown


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(REPO_ROOT), help="repo root to scan (default: this repo)")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if not (root / NAMES_FILE).exists():
        print(json.dumps({"ok": False, "problem": f"{NAMES_FILE} is missing"}))
        return 2
    unknown = find_unknown(root)
    if unknown is None:
        print(json.dumps({"ok": False, "problem": f"{NAMES_FILE} lists no tools"}))
        return 2
    print(json.dumps({"ok": not unknown, "unknown": unknown}, indent=2))
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
