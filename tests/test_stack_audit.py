"""stack_audit.py: the deterministic half of the stack-audit skill.

A stack audit is what a company's leadership reads to see progress since day one, so the
two things that must never happen are an invented target and a wrong comparison. Each test
builds its files in a temp directory (synthetic numbers, no client data), and most change
one thing in a valid file to show the check catches it. KPI names come from the real tool
profiles, so a renamed profile KPI breaks these tests as well as the audits that use it.

Run: python3 -m unittest tests.test_stack_audit -v
"""
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("stack_audit", REPO_ROOT / "scripts" / "stack_audit.py")
sa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sa)

KNOWN = sa.profile_kpis()


def kpis(**target_overrides):
    """A valid kpis data block: one profile KPI with a sourced target, one formula."""
    target = {"value": 5, "source": "set by Head of Sales on 2026-12-16", "by": "2027-03-31"}
    target.update(target_overrides)
    return {"kpis": [
        {"name": "Reply rate", "platform": "apollo", "profile_kpi": "Reply rate", "target": target},
        {"name": "Meetings per reply",
         "formula": "apollo:Meetings scheduled / apollo:Contacts replied"},
    ]}


def audit(date="2026-12-01", window="last_30_days", baseline=True, reply=3.2, mailboxes=2):
    """A valid audit data block over Apollo and HubSpot."""
    return {
        "date": date, "window": window, "baseline": baseline,
        "platforms": {
            "apollo": {"snapshot": {"mailboxes": mailboxes, "sequences": {"count": 4}},
                       "kpis": {"Reply rate": {"value": reply},
                                "Meetings scheduled": {"value": 6}}},
            "hubspot": {"snapshot": {"pipelines": 1},
                        "kpis": {"Open pipeline": {"value": None,
                                                   "unknown_reason": "no amounts on deals"}}},
        },
        "cross_tool": {"Meetings per reply": {"value": 0.3, "inputs": [
            "apollo:Meetings scheduled", "apollo:Contacts replied"]}},
    }


def write(data, name="f.md"):
    """Write a data block into a markdown file in a temp dir and return its path."""
    path = Path(tempfile.mkdtemp()) / name
    path.write_text("# file\n\n```json\n" + json.dumps(data) + "\n```\n", encoding="utf-8")
    return path


class ProfilesBackTheKpis(unittest.TestCase):
    """KPI names are read from the shipped tool profiles, not restated here."""

    def test_apollo_and_hubspot_kpis_are_known(self):
        """The names the fixtures use exist in the real profiles."""
        self.assertIn("Reply rate", KNOWN["apollo"])
        self.assertIn("Open pipeline", KNOWN["hubspot"])


class KpisFile(unittest.TestCase):
    """The KPI file is where targets live, so it is where invented numbers are stopped."""

    def test_a_valid_kpis_file_passes(self):
        """A profile KPI with a sourced target and a formula over profile KPIs pass."""
        self.assertEqual(sa.check_kpis(kpis(), KNOWN), [])

    def test_an_unsourced_target_is_refused(self):
        """The defect this file exists for: a target with no named source."""
        problems = sa.check_kpis(kpis(source="industry average"), KNOWN)
        self.assertTrue(any("unsourced target is refused" in p for p in problems))

    def test_a_target_with_no_source_at_all_is_refused(self):
        """Dropping the source key entirely is caught too."""
        data = kpis()
        del data["kpis"][0]["target"]["source"]
        self.assertTrue(any("target source must read" in p for p in sa.check_kpis(data, KNOWN)))

    def test_a_cited_benchmark_passes(self):
        """A benchmark is a valid source only with a name and an https link."""
        ok = sa.check_kpis(kpis(source="benchmark: Example Benchmark Report https://example.com/r"), KNOWN)
        self.assertEqual(ok, [])
        bad = sa.check_kpis(kpis(source="benchmark: Example Benchmark Report"), KNOWN)
        self.assertTrue(bad)

    def test_a_set_by_source_needs_a_date(self):
        """'set by the CEO' with no date cannot be checked later."""
        self.assertTrue(sa.check_kpis(kpis(source="set by the CEO"), KNOWN))

    def test_a_target_with_no_value_is_refused(self):
        """A target is a number."""
        self.assertTrue(any("no numeric value" in p
                            for p in sa.check_kpis(kpis(value="high"), KNOWN)))

    def test_a_bad_by_date_is_refused(self):
        """'by' is a date when given."""
        self.assertTrue(any("'by' must be" in p for p in sa.check_kpis(kpis(by="Q1"), KNOWN)))

    def test_a_kpi_missing_from_the_profile_is_refused(self):
        """A KPI must be one the platform's profile defines, with its source call."""
        data = kpis()
        data["kpis"][0]["profile_kpi"] = "Happiness index"
        self.assertTrue(any("is not a KPI in" in p for p in sa.check_kpis(data, KNOWN)))

    def test_a_formula_term_missing_from_a_profile_is_refused(self):
        """Every term of a cross-tool formula must be a profile KPI."""
        data = kpis()
        data["kpis"][1]["formula"] = "apollo:Meetings scheduled / hubspot:Vibes"
        self.assertTrue(any("hubspot:Vibes" in p for p in sa.check_kpis(data, KNOWN)))

    def test_a_formula_with_other_syntax_is_refused(self):
        """Only terms, numbers, + - * / and parentheses."""
        data = kpis()
        data["kpis"][1]["formula"] = "apollo:Meetings scheduled ** 2"
        self.assertTrue(sa.check_kpis(data, KNOWN))
        data["kpis"][1]["formula"] = "max(apollo:Meetings scheduled, 1)"
        self.assertTrue(sa.check_kpis(data, KNOWN))

    def test_a_kpi_with_neither_source_nor_formula_is_refused(self):
        """A name alone is not a KPI."""
        data = {"kpis": [{"name": "Momentum"}]}
        self.assertTrue(any("either platform and profile_kpi" in p
                            for p in sa.check_kpis(data, KNOWN)))

    def test_a_duplicate_kpi_is_refused(self):
        """Two rows with one name would make the diff ambiguous."""
        data = kpis()
        data["kpis"].append(dict(data["kpis"][1]))
        self.assertTrue(any("listed twice" in p for p in sa.check_kpis(data, KNOWN)))


class AuditFile(unittest.TestCase):
    """An audit records values the next audit compares against."""

    def test_a_valid_audit_passes(self):
        """The fixture audit passes."""
        self.assertEqual(sa.check_audit(audit(), KNOWN), [])

    def test_a_silent_null_is_refused(self):
        """A null with no reason reads as zero to anything that averages it."""
        data = audit()
        del data["platforms"]["hubspot"]["kpis"]["Open pipeline"]["unknown_reason"]
        self.assertTrue(any("silent null" in p for p in sa.check_audit(data, KNOWN)))

    def test_a_text_value_is_refused(self):
        """'about 4%' is not a measurement."""
        data = audit()
        data["platforms"]["apollo"]["kpis"]["Reply rate"]["value"] = "about 4%"
        self.assertTrue(any("must be a number or null" in p for p in sa.check_audit(data, KNOWN)))

    def test_a_platform_without_a_profile_is_refused(self):
        """Nothing is audited from a platform GTM OS has no profile for."""
        data = audit()
        data["platforms"]["salesforce"] = {"snapshot": {}, "kpis": {}}
        self.assertTrue(any("salesforce has no tool profile" in p
                            for p in sa.check_audit(data, KNOWN)))

    def test_a_kpi_not_in_the_profile_is_refused(self):
        """Audits record only KPIs a profile defines."""
        data = audit()
        data["platforms"]["apollo"]["kpis"]["Vibes"] = {"value": 1}
        self.assertTrue(any("'Vibes' is not in its tool profile" in p
                            for p in sa.check_audit(data, KNOWN)))

    def test_a_bad_date_and_missing_window_are_refused(self):
        """Without a date and window, nothing can be compared."""
        problems = sa.check_audit(audit(date="Dec 1", window=""), KNOWN)
        self.assertTrue(any("date must be" in p for p in problems))
        self.assertTrue(any("window is required" in p for p in problems))

    def test_a_cross_tool_value_without_inputs_is_refused(self):
        """A cross-tool number must say what it was computed from."""
        data = audit()
        data["cross_tool"]["Meetings per reply"]["inputs"] = []
        self.assertTrue(any("must list its inputs" in p for p in sa.check_audit(data, KNOWN)))


class Diff(unittest.TestCase):
    """The progress diff is arithmetic only and never compares unlike windows."""

    def test_kpi_change_and_percent(self):
        """Reply rate 3.2 -> 4.0 is +0.8 and +25%."""
        result = sa.diff(audit(), audit(date="2026-12-15", baseline=False, reply=4.0))
        row = next(r for r in result["kpis"] if r["kpi"] == "Reply rate")
        self.assertEqual(row["difference"], 0.8)
        self.assertEqual(row["percent_change"], 25.0)

    def test_different_windows_are_not_compared(self):
        """last_30_days against last_7_days is reported as not comparable, with no number."""
        result = sa.diff(audit(), audit(date="2026-12-15", window="last_7_days", reply=4.0))
        row = next(r for r in result["kpis"] if r["kpi"] == "Reply rate")
        self.assertIn("not comparable", row["note"])
        self.assertNotIn("difference", row)

    def test_unknown_values_get_no_number(self):
        """A null on either side yields a note, not a zero."""
        result = sa.diff(audit(), audit(date="2026-12-15"))
        row = next(r for r in result["kpis"] if r["kpi"] == "Open pipeline")
        self.assertNotIn("difference", row)
        self.assertIn("unknown", row["note"])

    def test_snapshot_changes_are_listed(self):
        """A changed field shows from and to."""
        result = sa.diff(audit(), audit(date="2026-12-15", mailboxes=3))
        change = next(c for c in result["snapshot"]["apollo"] if c["field"] == "mailboxes")
        self.assertEqual((change["from"], change["to"]), (2, 3))

    def test_target_gap_is_reported_with_its_source(self):
        """Gap before and after, with the target's source carried through."""
        result = sa.diff(audit(), audit(date="2026-12-15", reply=4.0), kpis())
        row = next(r for r in result["kpis"] if r["kpi"] == "Reply rate")
        self.assertEqual(row["target"]["gap_before"], 1.8)
        self.assertEqual(row["target"]["gap_after"], 1.0)
        self.assertIn("set by", row["target"]["source"])

    def test_zero_base_has_no_percent(self):
        """A change from zero has a difference but no percentage."""
        result = sa.diff(audit(reply=0), audit(date="2026-12-15", reply=2))
        row = next(r for r in result["kpis"] if r["kpi"] == "Reply rate")
        self.assertIsNone(row["percent_change"])


class DocumentedExamplesPass(unittest.TestCase):
    """The format doc's examples are what people copy; they must pass the check they describe."""

    def test_the_documented_kpis_and_audit_pass(self):
        """Block 1 of audit-files.md is a kpis file, block 2 an audit."""
        import re
        text = (REPO_ROOT / "skills" / "stack-audit" / "references" / "audit-files.md").read_text("utf-8")
        blocks = [json.loads(b) for b in re.findall(r"```json\s*\n(.*?)\n```", text, re.S)]
        self.assertGreaterEqual(len(blocks), 2)
        self.assertEqual(sa.check_kpis(blocks[0], KNOWN), [])
        self.assertEqual(sa.check_audit(blocks[1], KNOWN), [])


class Cli(unittest.TestCase):
    """Exit codes are the contract for the scheduled report and the audit trail."""

    def run_main(self, *argv):
        """Run the CLI and return (exit code, stdout)."""
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = sa.main(list(argv))
        return code, out.getvalue()

    def test_check_passes_and_fails(self):
        """0 for valid files, 1 for an unsourced target."""
        self.assertEqual(self.run_main("check", "--audit", str(write(audit())),
                                       "--kpis", str(write(kpis())))[0], 0)
        self.assertEqual(self.run_main("check", "--kpis",
                                       str(write(kpis(source="gut feel"))))[0], 1)

    def test_diff_refuses_a_broken_audit(self):
        """A diff never runs on an audit that fails its check."""
        bad = audit(date="2026-12-15")
        bad["platforms"]["apollo"]["kpis"]["Reply rate"]["value"] = "high"
        code, _ = self.run_main("diff", str(write(audit())), str(write(bad)))
        self.assertEqual(code, 1)

    def test_diff_json_output(self):
        """--json carries the structured diff."""
        code, out = self.run_main("diff", str(write(audit())),
                                  str(write(audit(date="2026-12-15", reply=4.0))), "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["to"], "2026-12-15")

    def test_missing_data_block_and_usage(self):
        """No data block fails the check; no subcommand is a usage error."""
        path = Path(tempfile.mkdtemp()) / "empty.md"
        path.write_text("# nothing\n", encoding="utf-8")
        self.assertEqual(self.run_main("check", "--audit", str(path))[0], 1)
        self.assertEqual(self.run_main()[0], 2)
        self.assertEqual(self.run_main("check")[0], 2)


if __name__ == "__main__":
    unittest.main()
