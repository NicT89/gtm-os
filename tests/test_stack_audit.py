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
    target = {"value": 5, "unit": "percent", "source": "set by Head of Sales on 2026-12-16",
              "by": "2027-03-31"}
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
            "apollo": {"scope": {"account": "acct-a", "reader": "RevOps lead"},
                       "snapshot": {"mailboxes": mailboxes, "sequences": {"count": 4}},
                       "kpis": {"Reply rate": {"value": reply, "unit": "percent"},
                                "Meetings scheduled": {"value": 6, "unit": "count"}}},
            "hubspot": {"scope": {"account": "portal-a", "reader": "RevOps lead"},
                        "snapshot": {"pipelines": 1},
                        "kpis": {"Open pipeline": {"value": None,
                                                   "unknown_reason": "no amounts on deals"}}},
        },
        "cross_tool": {"Meetings per reply": {"value": 0.3, "unit": "ratio", "inputs": [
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
        self.assertTrue(any("no finite numeric value" in p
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
        self.assertTrue(any("must be a finite number or null" in p for p in sa.check_audit(data, KNOWN)))

    def test_a_platform_without_a_profile_is_refused(self):
        """Nothing is audited from a platform GTM OS has no profile for."""
        data = audit()
        data["platforms"]["salesforce"] = {"snapshot": {}, "kpis": {}}
        self.assertTrue(any("salesforce has no tool profile" in p
                            for p in sa.check_audit(data, KNOWN)))

    def test_a_kpi_not_in_the_profile_is_refused(self):
        """Audits record only KPIs a profile defines."""
        data = audit()
        data["platforms"]["apollo"]["kpis"]["Vibes"] = {"value": 1, "unit": "count"}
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


class ReviewFindings(unittest.TestCase):
    """Each defect CodeRabbit found on the 1.20.0 PR, reproduced first, now pinned."""

    def test_an_unspaced_subtraction_parses(self):
        """'a:X-b:Y' is two terms and a minus, not a platform named '-b'."""
        data = {"kpis": [{"name": "Delivered less bounced",
                          "formula": "apollo:Emails sent-apollo:Bounces"}]}
        self.assertEqual(sa.check_kpis(data, KNOWN), [])

    def test_wrong_collection_types_are_problems_not_crashes(self):
        """kpis as a list, cross_tool as a list, platform as a list: reported, never raised."""
        bad = audit()
        bad["platforms"]["apollo"]["kpis"] = [1]
        bad["cross_tool"] = [1]
        problems = sa.check_audit(bad, KNOWN)
        self.assertTrue(any("apollo.kpis must be an object" in p for p in problems))
        self.assertTrue(any("cross_tool must be an object" in p for p in problems))
        data = {"kpis": [{"name": "x", "platform": ["apollo"], "profile_kpi": "Reply rate"}]}
        self.assertTrue(any("platform must be text" in p for p in sa.check_kpis(data, KNOWN)))

    def test_an_empty_list_is_not_silently_accepted(self):
        """[] used to pass through an `or {}`."""
        bad = audit()
        bad["platforms"]["apollo"]["kpis"] = []
        self.assertTrue(any("must be an object" in p for p in sa.check_audit(bad, KNOWN)))

    def test_nan_and_infinity_are_refused(self):
        """json.loads accepts NaN and 1e999; neither is a measurement or a target."""
        for value in (float("nan"), float("inf"), json.loads("1e999")):
            with self.subTest(value=value):
                bad = audit()
                bad["platforms"]["apollo"]["kpis"]["Reply rate"]["value"] = value
                self.assertTrue(sa.check_audit(bad, KNOWN))
                self.assertTrue(sa.check_kpis(kpis(value=value), KNOWN))

    def test_a_skipped_platform_is_not_reported_as_removed(self):
        """Apollo audited at baseline and skipped next time is 'not compared', not 'removed'."""
        later = audit(date="2026-12-15")
        del later["platforms"]["apollo"]
        result = sa.diff(audit(), later)
        self.assertNotIn("apollo", result["snapshot"])
        self.assertIn("audited only on 2026-12-01", result["not_compared"]["apollo"])
        self.assertFalse(any(r["platform"] == "apollo" for r in result["kpis"]))

    def test_a_different_account_or_reader_is_not_compared(self):
        """Two audits read by different users can differ for permission reasons alone."""
        a, b = audit(), audit(date="2026-12-15", reply=9.0)
        a["platforms"]["apollo"]["scope"] = {"account": "acct-a", "reader": "RevOps lead"}
        b["platforms"]["apollo"]["scope"] = {"account": "acct-a", "reader": "an SDR"}
        result = sa.diff(a, b)
        self.assertIn("different account or reader", result["not_compared"]["apollo"])
        self.assertFalse(any(r["platform"] == "apollo" for r in result["kpis"]))

    def test_different_units_are_not_compared_or_gapped(self):
        """A fraction against a percent target would report a wildly wrong gap."""
        a = audit()
        a["platforms"]["apollo"]["kpis"]["Reply rate"]["unit"] = "fraction"
        b = audit(date="2026-12-15", reply=4.0)
        b["platforms"]["apollo"]["kpis"]["Reply rate"]["unit"] = "percent"
        row = next(r for r in sa.diff(a, b)["kpis"] if r["kpi"] == "Reply rate")
        self.assertIn("units differ", row["note"])
        target_kpis = kpis(unit="percent")
        a2 = audit()
        a2["platforms"]["apollo"]["kpis"]["Reply rate"].update({"value": 0.032, "unit": "fraction"})
        b2 = audit(date="2026-12-15")
        b2["platforms"]["apollo"]["kpis"]["Reply rate"].update({"value": 0.04, "unit": "fraction"})
        row2 = next(r for r in sa.diff(a2, b2, target_kpis)["kpis"] if r["kpi"] == "Reply rate")
        self.assertNotIn("gap_before", row2["target"])
        self.assertIn("unit", row2["target"]["note"])

    def test_a_missing_unit_is_refused_on_values_and_targets(self):
        """With no unit on either side, 0.032 then 3.2 would diff as a hundredfold rise."""
        data = audit()
        del data["platforms"]["apollo"]["kpis"]["Reply rate"]["unit"]
        self.assertTrue(any("unit is required" in p for p in sa.check_audit(data, KNOWN)))
        target_kpis = kpis()
        del target_kpis["kpis"][0]["target"]["unit"]
        self.assertTrue(any("unit is required" in p for p in sa.check_kpis(target_kpis, KNOWN)))

    def test_cross_tool_inputs_must_name_an_audited_platform_and_profile_kpi(self):
        """An input the diff cannot parse would let an uncompared platform through."""
        for bad in ("apollo:Meetings scheduled / apollo:Contacts replied",
                    ["Apollo:Meetings scheduled"], ["Meetings scheduled (apollo)"],
                    ["salesforce:Deals"], ["hubspot:Nonexistent KPI"]):
            data = audit()
            data["cross_tool"]["Meetings per reply"]["inputs"] = bad
            self.assertTrue(any("input" in p for p in sa.check_audit(data, KNOWN)), bad)
        # A real profile KPI on a platform this audit skipped: only the platform guard fires.
        data = audit()
        del data["platforms"]["hubspot"]
        data["cross_tool"]["Meetings per reply"]["inputs"] = ["hubspot:Open pipeline"]
        self.assertTrue(any("platform this audit did not read" in p
                            for p in sa.check_audit(data, KNOWN)))

    def test_no_target_gap_across_different_windows(self):
        """A 7-day count against a 30-day one is not movement toward a target."""
        a = audit()
        b = audit(date="2026-12-15", window="last_7_days")
        row = next(r for r in sa.diff(a, b, kpis())["kpis"] if r["kpi"] == "Reply rate")
        self.assertNotIn("gap_before", row["target"])
        self.assertNotIn("gap_after", row["target"])
        self.assertIn("different windows", row["target"]["note"])

    def test_a_missing_scope_is_refused_and_not_compared(self):
        """Without a scope on both sides the diff cannot tell it read the same account."""
        data = audit()
        del data["platforms"]["hubspot"]["scope"]
        self.assertTrue(any("hubspot.scope is required" in p for p in sa.check_audit(data, KNOWN)))
        b = audit(date="2026-12-15", reply=4.0)
        d = sa.diff(data, b)
        self.assertIn("hubspot", d["not_compared"])
        self.assertNotIn("hubspot", d["snapshot"])
        self.assertFalse(any(r["platform"] == "hubspot" for r in d["kpis"]))

    def test_a_cross_tool_kpi_from_an_uncompared_platform_is_not_compared(self):
        """A cross-tool value moves when its input's account changed; that is not progress."""
        a = audit()
        b = audit(date="2026-12-15")
        b["platforms"]["apollo"]["scope"] = {"account": "acct-b", "reader": "RevOps lead"}
        b["cross_tool"]["Meetings per reply"]["value"] = 0.5
        row = sa.diff(a, b)["cross_tool"][0]
        self.assertIn("input platform not compared (apollo)", row["note"])
        self.assertNotIn("difference", row)

    def test_each_target_gap_uses_its_own_sides_unit(self):
        """An earlier fraction must not be gapped against a percent target."""
        a = audit()
        a["platforms"]["apollo"]["kpis"]["Reply rate"].update({"value": 0.032, "unit": "fraction"})
        b = audit(date="2026-12-15")
        b["platforms"]["apollo"]["kpis"]["Reply rate"].update({"value": 4.0, "unit": "percent"})
        row = next(r for r in sa.diff(a, b, kpis(unit="percent"))["kpis"]
                   if r["kpi"] == "Reply rate")
        self.assertNotIn("gap_before", row["target"])
        self.assertEqual(row["target"]["gap_after"], 1.0)
        self.assertIn("no gap_before", row["target"]["note"])


class BaselineIsProtected(unittest.TestCase):
    """The day-one record cannot be retaken, so the folder check guards it."""

    def folder(self, files):
        """Write {name: data or None} into a fresh stack-audits folder and return it."""
        root = Path(tempfile.mkdtemp()) / "stack-audits"
        root.mkdir()
        for name, data in files.items():
            text = "# x\n" if data is None else "# x\n\n```json\n" + json.dumps(data) + "\n```\n"
            (root / name).write_text(text, encoding="utf-8")
        return root

    def test_a_valid_history_passes(self):
        """One baseline, earliest, names matching dates; kpis.md is skipped."""
        root = self.folder({"2026-12-01-0900.md": audit(),
                            "2026-12-15-0900.md": audit(date="2026-12-15", baseline=False),
                            "kpis.md": kpis()})
        self.assertEqual(sa.check_history(root), [])

    def test_two_runs_on_one_day_get_two_files(self):
        """A same-day trial does not overwrite the baseline: the time is in the name."""
        root = self.folder({"2026-12-01-0900.md": audit(),
                            "2026-12-01-0930.md": audit(baseline=False)})
        self.assertEqual(sa.check_history(root), [])

    def test_a_second_baseline_fails(self):
        """A rerun that marks itself baseline is caught."""
        root = self.folder({"2026-12-01-0900.md": audit(),
                            "2026-12-15-0900.md": audit(date="2026-12-15")})
        self.assertTrue(any("exactly one audit must be the baseline" in p
                            for p in sa.check_history(root)))

    def test_no_baseline_fails(self):
        """A folder of audits with no day-one record cannot report progress."""
        root = self.folder({"2026-12-15-0900.md": audit(date="2026-12-15", baseline=False)})
        self.assertTrue(sa.check_history(root))

    def test_a_baseline_that_is_not_earliest_fails(self):
        """An earlier audit with a later baseline means the baseline was retaken."""
        root = self.folder({"2026-12-01-0900.md": audit(baseline=False),
                            "2026-12-15-0900.md": audit(date="2026-12-15")})
        self.assertTrue(any("is not the earliest" in p for p in sa.check_history(root)))

    def test_bad_names_and_mismatched_dates_fail(self):
        """A date-only name can collide; a name and date that disagree mislead the diff."""
        root = self.folder({"2026-12-01.md": audit(),
                            "2026-12-02-0900.md": audit(baseline=False)})
        problems = sa.check_history(root)
        self.assertTrue(any("named YYYY-MM-DD-HHMM" in p for p in problems))
        self.assertTrue(any("does not match the name" in p for p in problems))

    def test_pending_runs_are_not_history(self):
        """An unchecked run waits in pending/ and is never read as an audit."""
        root = self.folder({"2026-12-01-0900.md": audit()})
        (root / "pending").mkdir()
        (root / "pending" / "2026-12-02-0900.md").write_text("# broken\n", encoding="utf-8")
        self.assertEqual(sa.check_history(root), [])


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

    def test_diff_checks_the_kpis_file(self):
        """A diff given an unsourced target refuses rather than printing source: null."""
        code, _ = self.run_main("diff", str(write(audit())),
                                str(write(audit(date="2026-12-15"))),
                                "--kpis", str(write(kpis(source="gut feel"))))
        self.assertEqual(code, 1)

    def test_diff_refuses_a_kpis_file_with_no_data_block(self):
        """A KPI file with no data block used to drop every target silently."""
        path = Path(tempfile.mkdtemp()) / "kpis.md"
        path.write_text("# no data\n", encoding="utf-8")
        code, _ = self.run_main("diff", str(write(audit())),
                                str(write(audit(date="2026-12-15"))), "--kpis", str(path))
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
