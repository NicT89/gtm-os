"""check_tool_profiles.py: a tool profile the stack audit trusts must have the right shape.

The stack audit reads a platform through its profile. A profile whose snapshot names a
writing call would make a read-only audit write; a KPI with no source call is a number
with nothing behind it. Each test builds a small repo in a temp directory, so the real
profiles are never the thing under test, and most tests reintroduce one defect into an
otherwise valid profile and show it caught. The last class runs the check on the real repo.

Run: python3 -m unittest tests.test_check_tool_profiles -v
"""
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "check_tool_profiles.py"

spec = importlib.util.spec_from_file_location("check_tool_profiles", SCRIPT)
ctp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctp)

SUPPORT = """# Platform support

### Native

| Platform | Role | Evidence |
|---|---|---|
| **Acme CRM** | CRM | evidence |

### Generic

| Platform | Role | What is there |
|---|---|---|
| **Beta Mail** | Email | notes |
"""

VALID = """# Acme CRM tool profile

Intro.

## Snapshot

| Call | What the audit records |
|---|---|
| `acme_lists_index` | Lists and counts |
| `acme_report_show` | KPI values |

## Usage questions

- Who uses it?

## Underused features

| Feature | How the audit tells |
|---|---|
| Tracking | `acme_lists_index` returns none |

## KPIs

| KPI | Measures | Source call | Metric |
|---|---|---|---|
| Replies | Replies in the window | `acme_report_show` | `replies` |

## Known failure modes

- [Row 7](../known-failure-modes.md): zero looks like an ignored filter.

## Support tier

**Native**, per platform-support.md.
"""


def make_repo(profile_text=VALID, support_text=SUPPORT, name="acme.md", extra=None):
    """Create a temp repo with one profile and a platform-support file; return its root."""
    root = Path(tempfile.mkdtemp())
    folder = root / "references" / "tool-profiles"
    folder.mkdir(parents=True)
    (root / "references" / "platform-support.md").write_text(support_text, encoding="utf-8")
    (folder / name).write_text(profile_text, encoding="utf-8")
    for fname, text in (extra or {}).items():
        (folder / fname).write_text(text, encoding="utf-8")
    return root


def problems_for(profile_text, support_text=SUPPORT):
    """Check one profile in a fresh temp repo and return its problems."""
    root = make_repo(profile_text, support_text)
    path = root / "references" / "tool-profiles" / "acme.md"
    return ctp.check_profile(path, ctp.platform_tiers(root))


class ValidProfile(unittest.TestCase):
    """The baseline every defect test changes one thing in."""

    def test_the_valid_profile_passes(self):
        """A profile with every section in order, reads only and a matching tier passes."""
        self.assertEqual(problems_for(VALID), [])


class SectionDefects(unittest.TestCase):
    """The six sections are the contract the audit reads by heading."""

    def test_a_missing_section_fails(self):
        """Dropping Underused features is caught."""
        text = VALID.replace("## Underused features", "## Notes")
        self.assertTrue(any("sections must be exactly" in p for p in problems_for(text)))

    def test_sections_out_of_order_fail(self):
        """KPIs before Snapshot is caught even though every heading exists."""
        text = (VALID.replace("## Snapshot", "## TMP")
                .replace("## KPIs", "## Snapshot")
                .replace("## TMP", "## KPIs"))
        self.assertTrue(any("sections must be exactly" in p for p in problems_for(text)))

    def test_a_bad_title_fails(self):
        """The title is how the platform is matched to platform-support.md."""
        text = VALID.replace("# Acme CRM tool profile", "# Acme CRM")
        self.assertTrue(any("title must read" in p for p in problems_for(text)))


class CallDefects(unittest.TestCase):
    """The audit is read-only; a profile must not hand it a writing call."""

    def test_a_writing_call_in_the_snapshot_fails(self):
        """The defect this check exists for: a create call in the snapshot."""
        text = VALID.replace("`acme_lists_index`", "`acme_lists_create`", 1)
        self.assertIn("Snapshot names a writing call: acme_lists_create", problems_for(text))

    def test_each_write_word_is_caught(self):
        """Every word on the write list makes a call a write, wherever it sits in the name."""
        for word in sorted(ctp.WRITE_WORDS):
            with self.subTest(word=word):
                self.assertTrue(ctp.is_write(f"acme_records_{word}"))
                self.assertTrue(ctp.is_write(f"acme_{word}_records"))

    def test_read_names_are_not_writes(self):
        """The read verbs the real profiles use stay readable."""
        for call in ["apollo_fields_index", "apollo_emailer_campaigns_show",
                     "apollo_analytics_sync_report", "query_crm_data", "search_properties",
                     "get_user_details", "discover_hubspot_schema",
                     "apollo_usage_stats_credit_usage_stats", "apollo_users_api_profile"]:
            with self.subTest(call=call):
                self.assertFalse(ctp.is_write(call))

    def test_a_snapshot_row_with_no_call_fails(self):
        """A row that names no call cannot be run."""
        text = VALID.replace("| `acme_report_show` | KPI values |", "| the report | KPI values |")
        self.assertTrue(any("Snapshot row names no call" in p for p in problems_for(text)))

    def test_a_kpi_with_no_source_call_fails(self):
        """A KPI with nothing behind it is an invented number waiting to happen."""
        text = VALID.replace("| Replies | Replies in the window | `acme_report_show` |",
                             "| Replies | Replies in the window | ask the team |")
        self.assertIn("KPI 'Replies' has no source call", problems_for(text))

    def test_a_kpi_sourced_from_a_writing_call_fails(self):
        """A KPI read must not write."""
        text = VALID.replace("| Replies | Replies in the window | `acme_report_show` |",
                             "| Replies | Replies in the window | `acme_report_send` |")
        self.assertTrue(any("sourced from a writing call" in p for p in problems_for(text)))


class TierDefects(unittest.TestCase):
    """A profile cannot promote its platform past what platform-support.md claims."""

    def test_a_tier_that_disagrees_with_platform_support_fails(self):
        """Claiming Native for a Generic platform is caught."""
        support = SUPPORT.replace("**Acme CRM** | CRM | evidence", "**Zeta** | CRM | evidence") \
            .replace("**Beta Mail** | Email | notes", "**Acme CRM** | Email | notes")
        self.assertTrue(any("platform-support.md says Generic" in p
                            for p in problems_for(VALID, support)))

    def test_an_unknown_tier_fails(self):
        """Only the three tiers exist."""
        text = VALID.replace("**Native**, per", "**Supported**, per")
        self.assertTrue(any("Support tier must name exactly one" in p for p in problems_for(text)))

    def test_two_tiers_fail(self):
        """A tier section that hedges between two is caught."""
        text = VALID.replace("**Native**, per", "**Native** or **Generic**, per")
        self.assertTrue(any("Support tier must name exactly one" in p for p in problems_for(text)))

    def test_a_platform_missing_from_platform_support_fails(self):
        """A profile cannot exist ahead of the platform's support row."""
        support = SUPPORT.replace("**Acme CRM**", "**Other**")
        self.assertTrue(any("has no row" in p for p in problems_for(VALID, support)))


class FailureModeDefects(unittest.TestCase):
    """Failure modes are linked, never copied, or explicitly absent."""

    def test_no_link_and_no_none_line_fails(self):
        """A section with prose but no link is caught."""
        text = VALID.replace("- [Row 7](../known-failure-modes.md): zero looks like an ignored filter.",
                             "- Zero looks like an ignored filter.")
        self.assertTrue(any("Known failure modes links no row" in p for p in problems_for(text)))

    def test_none_recorded_yet_passes(self):
        """A new platform with no recorded failures says so and passes."""
        text = VALID.replace("- [Row 7](../known-failure-modes.md): zero looks like an ignored filter.",
                             "None recorded yet.")
        self.assertEqual(problems_for(text), [])


class Cli(unittest.TestCase):
    """Exit codes are the contract for CI and the audit trail."""

    def run_main(self, root):
        """Run the CLI on a root and return (exit code, stdout)."""
        out = io.StringIO()
        with redirect_stdout(out):
            code = ctp.main(["--root", str(root), "--json"])
        return code, out.getvalue()

    def test_a_valid_repo_exits_zero(self):
        """Pass is 0."""
        self.assertEqual(self.run_main(make_repo())[0], 0)

    def test_a_broken_profile_exits_one(self):
        """Fail is 1."""
        root = make_repo(VALID.replace("`acme_lists_index`", "`acme_lists_delete`", 1))
        self.assertEqual(self.run_main(root)[0], 1)

    def test_readme_and_underscore_files_are_skipped(self):
        """The folder's README and drafts are not profiles."""
        root = make_repo(extra={"README.md": "# not a profile", "_draft.md": "# not either"})
        self.assertEqual(self.run_main(root)[0], 0)

    def test_no_profiles_exits_two(self):
        """An empty folder is a usage problem, not a pass."""
        root = make_repo()
        (root / "references" / "tool-profiles" / "acme.md").unlink()
        self.assertEqual(self.run_main(root)[0], 2)


class ReviewFindings(unittest.TestCase):
    """Defects an independent review of 1.19.0 reproduced; each was fixed in 1.20.1."""

    def test_a_paid_call_from_the_credit_table_is_a_write(self):
        """A search that costs a credit is not a free read, whatever its verb says."""
        root = make_repo()
        (root / "references" / "apollo-credit-costs.md").write_text(
            "| Action | Cost |\n|---|---|\n"
            "| Company search (`mixed_companies/search`) | 1 credit per search |\n"
            "| People search (`mixed_people/api_search`) | **Free** |\n", encoding="utf-8")
        paid = ctp.paid_calls(root)
        self.assertIn("apollo_mixed_companies_search", paid)
        self.assertNotIn("apollo_mixed_people_api_search", paid)
        self.assertTrue(ctp.is_write("apollo_mixed_companies_search", paid))

    def test_a_missing_credit_table_makes_apollo_calls_unverifiable(self):
        """With no credit table, a paid search must not pass as a free read."""
        root = make_repo()
        self.assertIsNone(ctp.paid_calls(root))
        self.assertTrue(ctp.is_write("apollo_mixed_companies_search", None))
        self.assertTrue(ctp.is_write("apollo_users_search", None))
        self.assertFalse(ctp.is_write("acme_lists_index", None))

    def test_apollo_agents_and_unknown_verbs_are_writes(self):
        """An agent acts on the account; a name with no read verb fails safe."""
        for call in ("apollo_agent_connect_mailbox", "apollo_agent_fix_email_deliverability",
                     "acme_thing_frobnicate"):
            self.assertTrue(ctp.is_write(call), call)
        # An agent whose name happens to carry a read verb still acts on the account.
        self.assertTrue(ctp.is_write("apollo_agent_list_and_fix"))

    def test_a_second_table_in_a_section_is_read(self):
        """A writing call below a clean first table is still caught."""
        text = VALID.replace("## Usage questions",
                             "| Call | Note |\n|---|---|\n| `acme_lists_delete` | x |\n\n"
                             "## Usage questions")
        self.assertTrue(any("acme_lists_delete" in p for p in problems_for(text)))

    def test_a_not_built_platform_can_state_its_tier(self):
        """Not built is a prose list in platform-support.md and must still parse."""
        support = SUPPORT + "\n### Not built\n\n**Acme CRM, Gamma**, and anything else.\n"
        support = support.replace("| **Acme CRM** | CRM | evidence |\n", "")
        text = VALID.replace("**Native**, per", "**Not built**, per")
        self.assertEqual(problems_for(text, support), [])


class RealRepo(unittest.TestCase):
    """The profiles that ship must pass, and there must be some to check."""

    def test_the_shipped_profiles_pass(self):
        """Every profile in references/tool-profiles/ has the right shape."""
        found = ctp.profiles(REPO_ROOT)
        self.assertTrue(found, "no shipped profiles found; the check would pass vacuously")
        tiers = ctp.platform_tiers(REPO_ROOT)
        for path in found:
            with self.subTest(profile=path.name):
                self.assertEqual(ctp.check_profile(path, tiers, ctp.paid_calls(REPO_ROOT)), [])

    def test_apollo_and_hubspot_profiles_ship(self):
        """Phase 1 of the stack audit depends on both."""
        names = {p.name for p in ctp.profiles(REPO_ROOT)}
        self.assertTrue({"apollo.md", "hubspot.md"} <= names)


if __name__ == "__main__":
    unittest.main()
