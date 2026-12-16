#!/usr/bin/env python3
"""Check stack-audit files and the KPI file, and diff two stack audits.

A stack audit is a dated file in a company's own workspace (`stack-audits/YYYY-MM-DD.md`)
with a readable summary and one fenced ```json data block. `stack-audits/kpis.md` holds the
KPIs that company tracks, cross-tool formulas, and any targets. The contract is
skills/stack-audit/references/audit-files.md. This script is the deterministic half of the
`stack-audit` skill: it checks shape and does arithmetic, and never judges content.

What `check` fails on:
  audit file: no data block or bad JSON; a date that is not YYYY-MM-DD; no window; a
      platform not backed by a tool profile; a KPI not defined in that platform's profile;
      a KPI value that is neither a number nor null; a null with no unknown_reason; a
      cross-tool value without its inputs.
  kpis file: a KPI that names neither a profile KPI nor a formula; a profile KPI or formula
      term that no tool profile defines; a formula with anything but terms, numbers,
      + - * / and parentheses; a target with no value or no source; a source that is
      neither "set by <who> on YYYY-MM-DD" nor "benchmark: <name> <https link>". An
      unsourced target is how a number gets invented, so it is refused, not warned.

What `diff` reports between an earlier and a later audit: snapshot fields added, removed
or changed per platform; each KPI's change, as a difference and a percentage when both
values are numbers over the same window, "not comparable" when the windows differ; and, for
KPIs with a target in the kpis file, the distance to the target before and after. It does
not say "on track": that is a judgment for the person reading it.

Usage:
    python3 scripts/stack_audit.py check --audit stack-audits/2026-12-16.md [--kpis stack-audits/kpis.md]
    python3 scripts/stack_audit.py check --kpis stack-audits/kpis.md
    python3 scripts/stack_audit.py diff OLDER.md NEWER.md [--kpis stack-audits/kpis.md]
    Add --json for machine-readable output.

Exit codes: 0 pass, 1 a file failed its check, 2 usage error or unreadable file.
"""
import argparse
import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

_spec = importlib.util.spec_from_file_location(
    "check_tool_profiles", REPO_ROOT / "scripts" / "check_tool_profiles.py")
ctp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ctp)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATA_RE = re.compile(r"```json\s*\n(.*?)\n```", re.S)
TERM_RE = re.compile(r"([a-z0-9-]+):([^+\-*/()]+?)\s*(?=$|[+\-*/()])")
ALLOWED_OPS = (ast.Add, ast.Sub, ast.Mult, ast.Div)


def arithmetic_only(expr):
    """True when expr is numbers combined with + - * / and parentheses, nothing else."""
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError:
        return False
    for node in ast.walk(tree):
        if isinstance(node, (ast.Expression, ast.Load)) or isinstance(node, ALLOWED_OPS):
            continue
        if isinstance(node, ast.BinOp) and isinstance(node.op, ALLOWED_OPS):
            continue
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            continue
        if isinstance(node, (ast.USub, ast.UAdd)):
            continue
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
                and not isinstance(node.value, bool):
            continue
        return False
    return True
SET_BY_RE = re.compile(r"^set by .+ on \d{4}-\d{2}-\d{2}$", re.I)
BENCHMARK_RE = re.compile(r"^benchmark: .+ https://\S+$", re.I)


class FileProblem(Exception):
    """The file cannot be read at all, as opposed to failing its check."""


def profile_kpis(root=REPO_ROOT):
    """Map platform slug (profile file stem) -> set of KPI names its profile defines."""
    found = ctp.profiles(root) or []
    out = {}
    for path in found:
        body = dict(ctp.split_sections(path.read_text(encoding="utf-8")))
        out[path.stem] = {row[0] for row in ctp.table_rows(body.get("KPIs", "")) if row}
    return out


def read_data(path):
    """Return the parsed JSON data block of a markdown file."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as e:
        raise FileProblem(f"cannot read {path}: {e}")
    match = DATA_RE.search(text)
    if not match:
        return None
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as e:
        raise FileProblem(f"{path}: the ```json block does not parse ({e})")


def formula_terms(formula):
    """Return [(platform, kpi)] for every 'platform:KPI name' term, and the residue."""
    terms = [(m.group(1), m.group(2).strip()) for m in TERM_RE.finditer(formula)]
    residue = TERM_RE.sub(" 1 ", formula)
    return terms, residue


def check_target(name, target):
    """Problems with one KPI's target. A target is optional; if present it needs a source."""
    problems = []
    if not isinstance(target, dict):
        return [f"KPI {name!r}: target must be an object"]
    if not isinstance(target.get("value"), (int, float)) or isinstance(target.get("value"), bool):
        problems.append(f"KPI {name!r}: target has no numeric value")
    source = target.get("source")
    if not isinstance(source, str) or not (SET_BY_RE.match(source.strip())
                                           or BENCHMARK_RE.match(source.strip())):
        problems.append(f"KPI {name!r}: target source must read 'set by <who> on YYYY-MM-DD' "
                        "or 'benchmark: <name> <https link>'; an unsourced target is refused")
    by = target.get("by")
    if by is not None and (not isinstance(by, str) or not DATE_RE.match(by)):
        problems.append(f"KPI {name!r}: target 'by' must be YYYY-MM-DD when given")
    return problems


def check_kpis(data, known):
    """Problems with a kpis file's data block."""
    if not isinstance(data, dict) or not isinstance(data.get("kpis"), list):
        return ["kpis file: the data block must be an object with a 'kpis' list"]
    problems, names = [], set()
    for i, kpi in enumerate(data["kpis"]):
        if not isinstance(kpi, dict) or not isinstance(kpi.get("name"), str) or not kpi["name"].strip():
            problems.append(f"kpis[{i}]: every KPI needs a name")
            continue
        name = kpi["name"]
        if name in names:
            problems.append(f"KPI {name!r} is listed twice")
        names.add(name)
        platform, profile_kpi, formula = kpi.get("platform"), kpi.get("profile_kpi"), kpi.get("formula")
        if formula:
            if not isinstance(formula, str):
                problems.append(f"KPI {name!r}: formula must be text")
            else:
                terms, residue = formula_terms(formula)
                if not terms:
                    problems.append(f"KPI {name!r}: formula names no 'platform:KPI' term")
                for plat, term in terms:
                    if term not in known.get(plat, set()):
                        problems.append(f"KPI {name!r}: {plat}:{term} is not a KPI in "
                                        f"references/tool-profiles/{plat}.md")
                if not arithmetic_only(residue):
                    problems.append(f"KPI {name!r}: formula may use only terms, numbers, "
                                    "+ - * / and parentheses")
        elif platform and profile_kpi:
            if profile_kpi not in known.get(platform, set()):
                problems.append(f"KPI {name!r}: {platform}:{profile_kpi} is not a KPI in "
                                f"references/tool-profiles/{platform}.md")
        else:
            problems.append(f"KPI {name!r}: give either platform and profile_kpi, or a formula")
        if "target" in kpi and kpi["target"] is not None:
            problems.extend(check_target(name, kpi["target"]))
    return problems


def check_audit(data, known):
    """Problems with a stack-audit file's data block."""
    if not isinstance(data, dict):
        return ["audit: the data block must be an object"]
    problems = []
    if not isinstance(data.get("date"), str) or not DATE_RE.match(data["date"]):
        problems.append("audit: date must be YYYY-MM-DD")
    if not isinstance(data.get("window"), str) or not data["window"].strip():
        problems.append("audit: window is required (for example last_30_days)")
    if not isinstance(data.get("baseline"), bool):
        problems.append("audit: baseline must be true or false")
    platforms = data.get("platforms")
    if not isinstance(platforms, dict) or not platforms:
        problems.append("audit: platforms must name at least one platform")
        platforms = {}
    for plat, block in platforms.items():
        if plat not in known:
            problems.append(f"audit: {plat} has no tool profile in references/tool-profiles/")
            continue
        if not isinstance(block, dict):
            problems.append(f"audit: {plat} must be an object")
            continue
        if not isinstance(block.get("snapshot", {}), dict):
            problems.append(f"audit: {plat}.snapshot must be an object")
        for kname, kval in (block.get("kpis") or {}).items():
            if kname not in known[plat]:
                problems.append(f"audit: {plat} KPI {kname!r} is not in its tool profile")
            problems.extend(check_value(f"{plat} KPI {kname!r}", kval))
    for kname, kval in (data.get("cross_tool") or {}).items():
        problems.extend(check_value(f"cross-tool KPI {kname!r}", kval))
        if isinstance(kval, dict) and not kval.get("inputs"):
            problems.append(f"audit: cross-tool KPI {kname!r} must list its inputs")
    return problems


def check_value(label, kval):
    """A measured value is a number, or null with the reason it is unknown."""
    if not isinstance(kval, dict):
        return [f"audit: {label} must be an object with a value"]
    value = kval.get("value")
    if value is None:
        if not isinstance(kval.get("unknown_reason"), str) or not kval["unknown_reason"].strip():
            return [f"audit: {label} is null with no unknown_reason; a silent null reads as zero"]
        return []
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return [f"audit: {label} value must be a number or null"]
    return []


def _flat(prefix, obj, out):
    """Flatten nested dicts into dotted keys; lists compare as sorted lists."""
    if isinstance(obj, dict):
        for key, val in obj.items():
            _flat(f"{prefix}.{key}" if prefix else key, val, out)
    elif isinstance(obj, list):
        out[prefix] = sorted(json.dumps(v, sort_keys=True) for v in obj)
    else:
        out[prefix] = obj
    return out


def diff(old, new, kpis_data=None):
    """Return the progress diff between two audits as a dict."""
    result = {"from": old.get("date"), "to": new.get("date"), "snapshot": {}, "kpis": [],
              "cross_tool": []}
    targets = {}
    for kpi in (kpis_data or {}).get("kpis", []):
        if isinstance(kpi, dict) and kpi.get("target"):
            key = kpi.get("formula") and ("cross", kpi["name"]) or \
                (kpi.get("platform"), kpi.get("profile_kpi"))
            targets[key] = kpi["target"]
    for plat in sorted(set(old.get("platforms", {})) | set(new.get("platforms", {}))):
        a = (old.get("platforms", {}).get(plat) or {})
        b = (new.get("platforms", {}).get(plat) or {})
        fa, fb = _flat("", a.get("snapshot", {}), {}), _flat("", b.get("snapshot", {}), {})
        changes = []
        for key in sorted(set(fa) | set(fb)):
            if key not in fa:
                changes.append({"field": key, "change": "added", "to": fb[key]})
            elif key not in fb:
                changes.append({"field": key, "change": "removed", "from": fa[key]})
            elif fa[key] != fb[key]:
                changes.append({"field": key, "change": "changed", "from": fa[key], "to": fb[key]})
        result["snapshot"][plat] = changes
        ka, kb = a.get("kpis") or {}, b.get("kpis") or {}
        for name in sorted(set(ka) | set(kb)):
            result["kpis"].append(kpi_change(plat, name, ka.get(name), kb.get(name),
                                             old.get("window"), new.get("window"),
                                             targets.get((plat, name))))
    ca, cb = old.get("cross_tool") or {}, new.get("cross_tool") or {}
    for name in sorted(set(ca) | set(cb)):
        result["cross_tool"].append(kpi_change("cross-tool", name, ca.get(name), cb.get(name),
                                               old.get("window"), new.get("window"),
                                               targets.get(("cross", name))))
    return result


def kpi_change(plat, name, a, b, window_a, window_b, target):
    """One KPI's change between two audits. Arithmetic only; no verdict."""
    va = a.get("value") if isinstance(a, dict) else None
    vb = b.get("value") if isinstance(b, dict) else None
    row = {"platform": plat, "kpi": name, "from": va, "to": vb}
    if a is None or b is None:
        row["note"] = "only in one audit"
    elif window_a != window_b:
        row["note"] = f"not comparable: windows differ ({window_a} vs {window_b})"
    elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
        row["difference"] = round(vb - va, 4)
        row["percent_change"] = None if va == 0 else round((vb - va) / abs(va) * 100, 1)
    else:
        row["note"] = "unknown in at least one audit"
    if target and isinstance(target.get("value"), (int, float)):
        tv = target["value"]
        row["target"] = {"value": tv, "source": target.get("source"), "by": target.get("by")}
        if isinstance(va, (int, float)):
            row["target"]["gap_before"] = round(tv - va, 4)
        if isinstance(vb, (int, float)):
            row["target"]["gap_after"] = round(tv - vb, 4)
    return row


def render_diff(d):
    """Human-readable progress diff."""
    lines = [f"Progress diff: {d['from']} -> {d['to']}", ""]
    for plat, changes in d["snapshot"].items():
        lines.append(f"{plat}: {len(changes)} snapshot change(s)")
        for c in changes:
            if c["change"] == "changed":
                lines.append(f"  ~ {c['field']}: {c['from']} -> {c['to']}")
            elif c["change"] == "added":
                lines.append(f"  + {c['field']}: {c['to']}")
            else:
                lines.append(f"  - {c['field']}: was {c['from']}")
    lines += ["", "KPIs:"]
    for row in d["kpis"] + d["cross_tool"]:
        detail = row.get("note") or (f"{row['difference']:+}" +
                                     (f" ({row['percent_change']:+}%)"
                                      if row.get("percent_change") is not None else ""))
        line = f"  {row['platform']} / {row['kpi']}: {row['from']} -> {row['to']}  {detail}"
        if row.get("target"):
            t = row["target"]
            gaps = ", ".join(f"{k.replace('_', ' ')} {t[k]}" for k in ("gap_before", "gap_after")
                             if k in t)
            line += f"  [target {t['value']}" + (f" by {t['by']}" if t.get("by") else "") + \
                    f", {t['source']}" + (f"; {gaps}" if gaps else "") + "]"
        lines.append(line)
    return "\n".join(lines)


def main(argv=None):
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd")
    c = sub.add_parser("check")
    c.add_argument("--audit")
    c.add_argument("--kpis")
    c.add_argument("--json", action="store_true")
    d = sub.add_parser("diff")
    d.add_argument("older")
    d.add_argument("newer")
    d.add_argument("--kpis")
    d.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd not in ("check", "diff"):
        parser.print_usage(sys.stderr)
        return 2
    known = profile_kpis()
    try:
        if args.cmd == "check":
            if not args.audit and not args.kpis:
                print("check needs --audit, --kpis or both", file=sys.stderr)
                return 2
            problems = []
            for flag, fn in (("audit", check_audit), ("kpis", check_kpis)):
                path = getattr(args, flag)
                if path:
                    data = read_data(path)
                    problems += ([f"{path}: no ```json data block"] if data is None
                                 else [f"{path}: {p}" for p in fn(data, known)])
            if args.json:
                print(json.dumps({"ok": not problems, "problems": problems}, indent=2))
            else:
                print("ok" if not problems else "FAIL")
                for p in problems:
                    print(f"  - {p}")
            return 1 if problems else 0
        old, new = read_data(args.older), read_data(args.newer)
        kpis_data = read_data(args.kpis) if args.kpis else None
        if old is None or new is None:
            print("both audits need a ```json data block", file=sys.stderr)
            return 2
        problems = [f"{args.older}: {p}" for p in check_audit(old, known)] + \
                   [f"{args.newer}: {p}" for p in check_audit(new, known)]
        if problems:
            print(json.dumps({"ok": False, "problems": problems}, indent=2) if args.json
                  else "FAIL: fix the audits before diffing\n" + "\n".join(f"  - {p}" for p in problems))
            return 1
        result = diff(old, new, kpis_data)
        print(json.dumps(result, indent=2) if args.json else render_diff(result))
        return 0
    except FileProblem as e:
        print(str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
