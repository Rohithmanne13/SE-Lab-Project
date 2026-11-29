"""Checks of the Stage 4 review documents (SRS 6.8, UI-2, SE-5, TQ-8).

The requirement walkthrough docs/demo/requirement-walkthrough.md must quote existing files, line ranges and test
methods, so the live walkthrough never points at something that has moved. Run: python3 -m unittest tests.test_demo_docs -v
"""
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEMO = REPO / "docs" / "demo"
COLLECTION = REPO / "docs" / "api" / "financial-ledger.postman_collection.json"


def request_names():
    data = json.loads(COLLECTION.read_text(encoding="utf-8"))
    return {folder["name"]: [item["name"] for item in folder["item"]] for folder in data["item"]}


def quoted_paths(text):
    """Backquoted repository paths such as `docs/user-guide.md` or `src/test/java/.../X.java`."""
    return {p for p in re.findall(r"`((?:docs|src|skills|scripts|brain|tests)/[^`\s]+)`", text)}


class WalkthroughTest(unittest.TestCase):
    text = (DEMO / "requirement-walkthrough.md").read_text(encoding="utf-8")

    def test_quoted_paths_exist(self):
        for path in quoted_paths(self.text):
            self.assertTrue((REPO / path).exists(), path)

    def test_quoted_line_ranges_exist(self):
        ranges = re.findall(r"`((?:src|docs)/[^`]+)`, lines? (\d+)(?:-(\d+))?", self.text)
        self.assertGreaterEqual(len(ranges), 4)
        for path, start, end in ranges:
            lines = (REPO / path).read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(int(end or start), len(lines), f"{path} has only {len(lines)} lines")

    def test_named_code_is_at_the_quoted_lines(self):
        service = (REPO / "src/main/java/edu/iiitb/team007/ledger/service/IdempotencyService.java").read_text(
            encoding="utf-8").splitlines()
        self.assertIn("public static String fingerprint(", service[45])
        self.assertIn("public IdempotentResult execute(", service[52])
        self.assertIn("records.insert(", "\n".join(service[63:68]))
        controller = (REPO / "src/main/java/edu/iiitb/team007/ledger/api/TransferController.java").read_text(
            encoding="utf-8").splitlines()
        self.assertIn("IdempotencyKeys.require", controller[30])
        self.assertIn("IdempotencyService.fingerprint", controller[35])
        schema = (REPO / "src/main/resources/db/migration/V1__schema.sql").read_text(encoding="utf-8").splitlines()
        self.assertIn("CREATE TABLE idempotency_records", schema[50])

    def test_named_tests_exist(self):
        for cls, method in re.findall(r"`(?:api|support)/(\w+Test)\.(\w+)`", self.text):
            matches = list((REPO / "src" / "test").rglob(f"{cls}.java"))
            self.assertEqual(len(matches), 1, cls)
            self.assertIn(f"void {method}(", matches[0].read_text(encoding="utf-8"), f"{cls}.{method}")
