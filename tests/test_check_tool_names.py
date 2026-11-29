"""check_tool_names.py: no file may name an Apollo tool the connector does not expose.

The scenario this guards (2026-11-28): three files told operators to call a
field-creation tool the connector never had. Each test builds a small repo in a temp
directory with its own names file, so the real repo's list is never the thing under
test, and the first test is the defect reintroduced.

Run: python3 -m unittest tests.test_check_tool_names -v
"""
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "check_tool_names.py"

spec = importlib.util.spec_from_file_location("check_tool_names", SCRIPT)
ctn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctn)

NAMES = """# Apollo connector tool names

```
apollo_fields_index
apollo_labels_create
```

## Identifiers that look like tools and are not

```
apollo_credits
```
"""


def make_repo(skill_text, names_text=NAMES):
    """Create a temp repo with one skill file and a names file; return its root."""
    root = Path(tempfile.mkdtemp())
    (root / "references").mkdir()
    (root / "references" / "apollo-tool-names.md").write_text(names_text, encoding="utf-8")
    (root / "skills" / "demo").mkdir(parents=True)
    (root / "skills" / "demo" / "SKILL.md").write_text(skill_text, encoding="utf-8")
    return root


def run(root):
    out = io.StringIO()
    with redirect_stdout(out):
        code = ctn.main(["--root", str(root)])
    return code, out.getvalue()


class TheToolNameCheck(unittest.TestCase):
    def test_the_original_defect_is_caught(self):
        # The 1.17.0 through 1.17.2 text, with the nonexistent name spelled out.
        root = make_repo("Create the field with `apollo_fields_create`, approved per field.\n")
        code, out = run(root)
        self.assertEqual(code, 1)
        self.assertIn("apollo_fields_create", out)
        self.assertIn("skills/demo/SKILL.md", out)

    def test_known_tools_pass(self):
        root = make_repo("List with `apollo_fields_index`, create lists with `apollo_labels_create`.\n")
        self.assertEqual(run(root)[0], 0)

    def test_declared_non_tools_pass(self):
        root = make_repo("The manifest records `apollo_credits` spent per stage.\n")
        self.assertEqual(run(root)[0], 0)

    def test_the_names_file_is_not_scanned_as_a_claim(self):
        # A bogus name inside the names file's own prose must not be reported as
        # found-in-the-repo; the file is the list, never evidence.
        names = NAMES + "\nProse mentioning apollo_definitely_fake here.\n"
        root = make_repo("Uses `apollo_fields_index` only.\n", names_text=names)
        self.assertEqual(run(root)[0], 0)

    def test_changelog_is_skipped_as_history(self):
        root = make_repo("Uses `apollo_fields_index` only.\n")
        (root / "references" / "CHANGELOG.md").write_text("Removed `apollo_fields_create`.\n")
        self.assertEqual(run(root)[0], 0)

    def test_scripts_are_scanned_too(self):
        root = make_repo("Uses `apollo_fields_index` only.\n")
        (root / "scripts").mkdir()
        (root / "scripts" / "x.py").write_text('HINT = "run apollo_fields_create first"\n')
        code, out = run(root)
        self.assertEqual(code, 1)
        self.assertIn("scripts/x.py", out)

    def test_missing_or_empty_names_file_is_a_usage_error(self):
        root = make_repo("anything\n")
        (root / "references" / "apollo-tool-names.md").unlink()
        self.assertEqual(run(root)[0], 2)
        root = make_repo("anything\n", names_text="# no fenced block here\n")
        self.assertEqual(run(root)[0], 2)


class TheRealRepo(unittest.TestCase):
    def test_the_repo_passes_its_own_check(self):
        code, out = run(REPO_ROOT)
        self.assertEqual(code, 0, out)

    def test_the_names_file_lists_the_index_tool(self):
        # A sanity floor so an emptied list cannot pass by matching nothing.
        tools, _ = ctn.load_names(REPO_ROOT)
        self.assertIn("apollo_fields_index", tools)
        self.assertGreater(len(tools), 50)


if __name__ == "__main__":
    unittest.main()
