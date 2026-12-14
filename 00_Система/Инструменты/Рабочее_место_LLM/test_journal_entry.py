import tempfile
import unittest
from pathlib import Path
from install_journal_rules import plan, FILES
from journal_entry import write_entry


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.name = "docs/iteration-log.md"
        self.path = self.root / self.name
        self.path.parent.mkdir()
        self.original = b"\xef\xbb\xbf# Existing journal\r\n\r\n## Previous\r\nKeep this.\r\n"
        self.path.write_bytes(self.original)
        self.data = dict(id="task-001", timestamp="2026-12-14T12:30:00+01:00",
                         title="Check filter", request="Preserve the selected channel ID.",
                         done="Updated the filter.", verification="Synthetic scenario passed.",
                         status="готово", agrav="unavailable", memorydb="unavailable")
    def tearDown(self):
        self.tmp.cleanup()
    def test_all_harness_rules_one_journal_idempotent(self):
        source = "---\nname: project-iteration-log\n---\n# Contract\n"
        for path, (_, content) in plan(self.root, source, FILES.values(), self.name).items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.assertFalse(plan(self.root, source, FILES.values(), self.name))
        for name in FILES.values():
            self.assertIn(self.name, (self.root / name).read_text(encoding="utf-8-sig"))
        self.assertEqual(write_entry(self.root, self.name, self.data, "plan"), "would-update")
        self.assertEqual(self.path.read_bytes(), self.original)
        self.assertEqual(write_entry(self.root, self.name, self.data, "apply"), "written")
        self.assertEqual(write_entry(self.root, self.name, self.data, "apply"), "unchanged")
        self.assertEqual(write_entry(self.root, self.name, self.data, "check"), "unchanged")
        result = self.path.read_bytes()
        self.assertTrue(result.startswith(b"\xef\xbb\xbf"))
        self.assertIn(b"## Previous\r\nKeep this.\r\n", result)
        self.assertEqual(result.count(b"task-001:begin"), 1)
        self.assertFalse(list(self.root.glob("iteration-log.md")))
    def test_retry_updates_entry_without_duplication(self):
        write_entry(self.root, self.name, self.data, "apply")
        self.data["done"] = "Updated after another harness continued the task."
        self.assertEqual(write_entry(self.root, self.name, self.data, "check"), "missing-or-different")
        self.assertEqual(write_entry(self.root, self.name, self.data, "apply"), "written")
        result = self.path.read_text(encoding="utf-8-sig")
        self.assertEqual(result.count("task-001:begin"), 1)
        self.assertIn(self.data["done"], result)
        self.assertNotIn("Updated the filter.", result)
    def test_incomplete_requires_next_step_and_known_timestamp(self):
        for changes in ({"status": "частично"}, {"timestamp": "2026-12-14T12:30"},
                        {"request": "line one\nline two"}, {"id": "../escape"}):
            with self.assertRaises(ValueError):
                write_entry(self.root, self.name, {**self.data, **changes}, "apply")
        self.assertEqual(self.path.read_bytes(), self.original)
    def test_missing_requires_explicit_create_and_no_path_escape(self):
        with self.assertRaises(ValueError):
            write_entry(self.root, "new.md", self.data, "apply")
        with self.assertRaises(ValueError):
            write_entry(self.root, "../escape.md", self.data, "apply", True)
        self.assertEqual(write_entry(self.root, "new.md", self.data, "apply", True), "written")
    def test_concurrent_writer_lock(self):
        lock = self.path.with_name(self.path.name + ".agrav-write.lock")
        lock.write_text("test", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            write_entry(self.root, self.name, self.data, "apply")
        self.assertEqual(self.path.read_bytes(), self.original)
        self.assertTrue(lock.exists())

if __name__ == "__main__":
    unittest.main()
