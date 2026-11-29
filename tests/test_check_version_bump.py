"""check_version_bump.py: a PR's VERSION must be strictly greater than the base's.

The scenario this guards (2026-11-28): two release PRs opened from the same main both
took 1.17.1; the second to merge would have released a number that already existed.
`check_version_sync.py` passed on both, because it only compares VERSION with
plugin.json. Each test here is a case that check could not see.

Run: python3 -m unittest tests.test_check_version_bump -v
"""
import importlib.util
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "check_version_bump.py"

spec = importlib.util.spec_from_file_location("check_version_bump", SCRIPT)
cvb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cvb)


def run(argv):
    """Run the CLI with argv, returning (exit_code, stdout)."""
    out = io.StringIO()
    with redirect_stdout(out):
        code = cvb.main(argv)
    return code, out.getvalue()


class CompareVersions(unittest.TestCase):
    def test_higher_patch_passes(self):
        self.assertTrue(cvb.compare("1.17.3", "1.17.2")["ok"])

    def test_higher_minor_passes_even_with_lower_patch(self):
        self.assertTrue(cvb.compare("1.18.0", "1.17.9")["ok"])

    def test_equal_versions_fail_this_is_the_collision(self):
        result = cvb.compare("1.17.1", "1.17.1")
        self.assertFalse(result["ok"])
        self.assertIn("equals", result["problem"])

    def test_lower_version_fails(self):
        self.assertFalse(cvb.compare("1.17.0", "1.17.2")["ok"])

    def test_comparison_is_numeric_not_lexical(self):
        # "1.17.10" > "1.17.9" numerically; a string compare would call it lower.
        self.assertTrue(cvb.compare("1.17.10", "1.17.9")["ok"])

    def test_malformed_version_is_reported_not_passed(self):
        self.assertFalse(cvb.compare("1.17", "1.17.2")["ok"])
        self.assertFalse(cvb.compare("1.17.3", "v1.17.2")["ok"])


class CommandLine(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(run(["--base-version", "1.0.0", "--head-version", "1.0.1"])[0], 0)
        self.assertEqual(run(["--base-version", "1.0.1", "--head-version", "1.0.1"])[0], 1)
        self.assertEqual(run(["--base-version", "1.0.2", "--head-version", "1.0.1"])[0], 1)
        self.assertEqual(run(["--base-version", "nope", "--head-version", "1.0.1"])[0], 2)

    def test_reads_repo_version_file_by_default(self):
        current = (REPO_ROOT / "VERSION").read_text().strip()
        code, out = run(["--base-version", "0.0.1"])
        self.assertEqual(code, 0)
        self.assertIn(f'"head": "{current}"', out)

    def test_an_explicitly_empty_head_version_fails_rather_than_falling_back(self):
        # Caught in review: truthiness fell back to ./VERSION on "", which passed.
        code, out = run(["--base-version", "0.0.0", "--head-version", ""])
        self.assertEqual(code, 2)
        self.assertIn("not x.y.z", out)

    def test_unreadable_base_ref_is_a_usage_error_not_a_pass(self):
        code, out = run(["--base", "refs/no/such/ref"])
        self.assertEqual(code, 2)
        self.assertIn('"ok": false', out)


if __name__ == "__main__":
    unittest.main()
