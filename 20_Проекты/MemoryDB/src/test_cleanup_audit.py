import json
import tempfile
import unittest
from pathlib import Path
from cleanup import audit_records

class CleanupTests(unittest.TestCase):
    def test_missing_source_and_duplicate_do_not_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            records = root / "records"
            records.mkdir()
            for ident in ("one", "two"):
                (records / (ident + ".json")).write_text(json.dumps({
                    "id": ident, "fact": " Same fact ", "project_context": "P",
                    "source_file": "absent.md"}), encoding="utf-8")
            before = {p.name: p.read_bytes() for p in records.iterdir()}
            result = audit_records(records, root)
            self.assertEqual(len(result["source_warnings"]), 2)
            self.assertEqual(len(result["exact_duplicate_candidates"]), 1)
            self.assertEqual(before, {p.name: p.read_bytes() for p in records.iterdir()})

if __name__ == "__main__":
    unittest.main()
