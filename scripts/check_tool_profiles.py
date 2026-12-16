#!/usr/bin/env python3
"""Check the shape of every tool profile under references/tool-profiles/.

A tool profile tells the stack audit what to read from one platform and which KPIs that
platform can report. The audit trusts it, so a profile that names a writing call in its
snapshot, or a KPI with no call behind it, would make a read-only audit write, or make a
number up. This script checks the shape that rules those out. It never judges content:
whether a usage question is a good question is review, not a check.

What fails:
  - a missing or out-of-order section (the six in references/tool-profiles/README.md)
  - a snapshot or KPI call whose name says it writes (create, update, send, enrich, ...)
  - a KPI row whose source call is empty
  - a support tier that is not exactly one of Native, Generic, Not built
  - a support tier that disagrees with the platform's row in references/platform-support.md
  - a failure-modes section with neither a link to known-failure-modes.md nor "None recorded yet."

README.md and files starting with "_" in the folder are not profiles and are skipped.

Usage:
    python3 scripts/check_tool_profiles.py [--root PATH] [--json]

Exit codes: 0 pass, 1 a profile failed, 2 no profiles folder or no profiles in it.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = Path("references") / "tool-profiles"
SUPPORT_DOC = Path("references") / "platform-support.md"

SECTIONS = [
    "Snapshot",
    "Usage questions",
    "Underused features",
    "KPIs",
    "Known failure modes",
    "Support tier",
]
TIERS = {"Native", "Generic", "Not built"}

# A call is a write if any underscore-separated part of its name is one of these. Reads are
# named search, index, show, get, query, list, discover, report, profile, stats.
WRITE_WORDS = {
    "create", "update", "delete", "add", "remove", "send", "approve", "merge", "purchase",
    "complete", "skip", "run", "enrich", "match", "validate", "import", "upload", "publish",
    "manage", "submit", "install", "edit", "bulk", "log", "stop", "archive", "set",
}
CALL_RE = re.compile(r"`([a-z][a-z0-9_]*)`")


def is_write(call):
    """True when the call's name says it changes something or spends to fetch it."""
    return any(part in WRITE_WORDS for part in call.split("_"))


def split_sections(text):
    """Return [(heading, body)] for every '## ' heading, in order."""
    parts = re.split(r"^## (.+?)\s*$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def table_rows(body):
    """Return the data rows of the first markdown table in body, each a list of cells."""
    rows, seen_header = [], False
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if seen_header and rows:
                break
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not seen_header:
            seen_header = True
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows


def platform_tiers(root):
    """Map platform name -> tier from platform-support.md's '### Tier' sections."""
    path = root / SUPPORT_DOC
    if not path.exists():
        return {}
    tiers, current = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"^### (.+?)\s*$", line)
        if heading:
            current = heading.group(1).strip() if heading.group(1).strip() in TIERS else None
            continue
        row = re.match(r"^\|\s*\*\*(.+?)\*\*\s*\|", line)
        if current and row:
            tiers[row.group(1).strip()] = current
    return tiers


def platform_name(text):
    """The platform a profile is for, from its '# <Platform> tool profile' title."""
    m = re.match(r"^# (.+?) tool profile\s*$", text, flags=re.M)
    return m.group(1).strip() if m else None


def check_profile(path, tiers):
    """Return a list of problems with one profile."""
    text = path.read_text(encoding="utf-8")
    problems = []
    platform = platform_name(text)
    if not platform:
        problems.append("title must read '# <Platform> tool profile'")

    sections = split_sections(text)
    headings = [h for h, _ in sections]
    if headings != SECTIONS:
        problems.append(f"sections must be exactly {SECTIONS} in order; found {headings}")
    body = dict(sections)

    snapshot = table_rows(body.get("Snapshot", ""))
    if "Snapshot" in body and not snapshot:
        problems.append("Snapshot has no table of calls")
    for row in snapshot:
        calls = CALL_RE.findall(row[0]) if row else []
        if not calls:
            problems.append(f"Snapshot row names no call: {row[0] if row else ''!r}")
        for call in calls:
            if is_write(call):
                problems.append(f"Snapshot names a writing call: {call}")

    kpis = table_rows(body.get("KPIs", ""))
    if "KPIs" in body and not kpis:
        problems.append("KPIs has no table")
    for row in kpis:
        name = row[0] if row else ""
        if len(row) < 3 or not CALL_RE.findall(row[2]):
            problems.append(f"KPI {name!r} has no source call")
            continue
        for call in CALL_RE.findall(row[2]):
            if is_write(call):
                problems.append(f"KPI {name!r} is sourced from a writing call: {call}")

    failures = body.get("Known failure modes", "")
    if "Known failure modes" in body and "known-failure-modes.md" not in failures \
            and "None recorded yet." not in failures:
        problems.append("Known failure modes links no row of known-failure-modes.md "
                        "and does not say 'None recorded yet.'")

    tier_body = body.get("Support tier", "")
    found = [t for t in TIERS if f"**{t}**" in tier_body]
    if "Support tier" in body and len(found) != 1:
        problems.append(f"Support tier must name exactly one of {sorted(TIERS)} in bold; "
                        f"found {sorted(found)}")
    elif found and platform:
        expected = tiers.get(platform)
        if expected is None:
            problems.append(f"{platform} has no row in {SUPPORT_DOC}; add it there first")
        elif expected != found[0]:
            problems.append(f"Support tier says {found[0]} but {SUPPORT_DOC} says {expected}")
    return problems


def profiles(root):
    """Every profile file, skipping README.md and files starting with '_'."""
    folder = root / PROFILE_DIR
    if not folder.is_dir():
        return None
    return sorted(p for p in folder.glob("*.md")
                  if p.name != "README.md" and not p.name.startswith("_"))


def main(argv=None):
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(REPO_ROOT), help="repo root (default: this repo)")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    found = profiles(root)
    if not found:
        message = f"no tool profiles found in {PROFILE_DIR}"
        print(json.dumps({"ok": False, "problem": message}) if args.json else message)
        return 2
    tiers = platform_tiers(root)
    results = {str(p.relative_to(root)): check_profile(p, tiers) for p in found}
    ok = not any(results.values())
    if args.json:
        print(json.dumps({"ok": ok, "profiles": results}, indent=2))
    else:
        for name, problems in results.items():
            print(f"{'ok  ' if not problems else 'FAIL'}  {name}")
            for problem in problems:
                print(f"        - {problem}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
