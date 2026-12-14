"""Isolated vault-index regression tests. No production Qdrant or model downloads."""
import importlib.util
import sys
import tempfile
import types
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

class FakeDB:
    def __init__(self):
        self.state = {}
        self.writes = []
        self.deleted = []
        self.fail = False

    def get_note_index_state(self):
        return self.state.copy()

    def save_note_chunks(self, mid, path, digest, chunks):
        self.writes.append((mid, path))
        if self.fail:
            return False
        self.state[mid] = {"paths": {path}, "hashes": {digest},
                           "ids": {str(uuid.uuid5(uuid.UUID(mid), f"chunk_{i}")) for i in range(len(chunks))}}
        return True

    def delete_note_chunks(self, mid):
        self.deleted.append(mid)
        self.state.pop(mid, None)
        return True

class VaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "README_AI.md").write_text("# AGrav", encoding="utf-8")
        self.notes = self.root / "00_Система"
        self.notes.mkdir()
        self.db = FakeDB()
        cfg = types.ModuleType("src.config")
        cfg.BASE_DIR = Path(__file__).parent.parent
        database = types.ModuleType("src.database")
        database.MemoryDatabase = FakeDB
        spec = importlib.util.spec_from_file_location("vault_test_module", Path(__file__).with_name("vault_indexer.py"))
        mod = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"src.config": cfg, "src.database": database}), patch.dict("os.environ", {"AGRAV_ROOT": str(self.root)}):
            spec.loader.exec_module(mod)
        self.indexer = mod.VaultIndexer(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name="Note.md"):
        p = self.notes / name
        p.write_text("# Note\n\nBody", encoding="utf-8")
        return p

    def test_create_idempotent_restore_and_move(self):
        p = self.make()
        self.assertEqual(self.indexer.sync()["created"], 1)
        self.assertEqual(self.indexer.sync()["skipped"], 1)
        self.db.state.clear()
        self.assertEqual(self.indexer.sync()["updated"], 1)
        p.rename(self.notes / "Moved.md")
        self.assertEqual(self.indexer.sync()["updated"], 1)
        self.assertTrue(self.db.writes[-1][1].endswith("Moved.md"))

    def test_dry_run_no_write(self):
        p = self.make()
        old = p.read_bytes()
        self.assertEqual(self.indexer.sync(dry_run=True)["created"], 1)
        self.assertEqual(p.read_bytes(), old)
        self.assertFalse(self.db.writes)

    def test_duplicate_identity_protects_index(self):
        p = self.make()
        self.indexer.sync()
        (self.notes / "Copy.md").write_bytes(p.read_bytes())
        self.db.writes.clear()
        self.assertTrue(self.indexer.sync()["cleanup_skipped"])
        self.assertFalse(self.db.writes)
        self.assertFalse(self.db.deleted)

    def test_invalid_yaml_no_cleanup(self):
        self.make()
        self.indexer.sync()
        (self.notes / "Note.md").write_text("---\n[bad\n---\n", encoding="utf-8")
        self.assertGreater(self.indexer.sync()["errors"], 0)
        self.assertFalse(self.db.deleted)

    def test_failed_write_does_not_update_metadata(self):
        p = self.make()
        old = p.read_bytes()
        self.db.fail = True
        self.assertGreater(self.indexer.sync()["errors"], 0)
        self.assertEqual(p.read_bytes(), old)

    def test_explicit_historical_note_removed_from_derived_index_only(self):
        p = self.make()
        self.indexer.sync()
        mid = next(iter(self.db.state))
        before = p.read_text(encoding="utf-8").replace("---\n", "---\nagrav_index: false\n", 1)
        p.write_text(before, encoding="utf-8")
        self.assertEqual(self.indexer.sync(dry_run=True)["deleted"], 1)
        self.assertIn(mid, self.db.state)
        self.assertEqual(self.indexer.sync()["deleted"], 1)
        self.assertNotIn(mid, self.db.state)
        self.assertEqual(p.read_text(encoding="utf-8"), before)

    def test_recovery_code_file_is_not_read_or_indexed(self):
        self.make()
        private = self.notes / "github-recovery-codes.md"
        private.write_text("# Synthetic private placeholder", encoding="utf-8")
        original = private.read_bytes()
        with patch.object(self.indexer, "parse_markdown_file", wraps=self.indexer.parse_markdown_file) as read:
            self.assertEqual(self.indexer.sync()["created"], 1)
            self.assertNotIn(private, [call.args[0] for call in read.call_args_list])
        self.assertEqual(private.read_bytes(), original)
        self.assertFalse(any("recovery-codes" in path for _, path in self.db.writes))

    def test_invalid_root_refused(self):
        self.indexer.root_path = self.root / "missing"
        with self.assertRaises(ValueError):
            self.indexer.sync()

if __name__ == "__main__":
    unittest.main()
