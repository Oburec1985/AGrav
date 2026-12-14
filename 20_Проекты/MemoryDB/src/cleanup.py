"""Read-only MemoryDB audit. Missing sources or similarity never authorize deletion."""
import argparse
import collections
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

def normalized(text):
    return " ".join(str(text).casefold().split())

def audit_records(records, root):
    errors, warnings = [], []
    groups = collections.defaultdict(list)
    for path in sorted(records.glob("*.json")):
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(item, dict) or not item.get("id") or not item.get("fact"):
                raise ValueError("invalid fact")
            ident = str(item["id"])
            if path.stem != ident:
                errors.append({"file": path.name, "reason": "ID differs from filename"})
            groups[(normalized(item.get("project_context") or "global"), normalized(item["fact"]))].append(ident)
            source = item.get("source_file")
            if not source:
                warnings.append({"id": ident, "reason": "no source specified"})
            elif re.match(r"^[A-Za-z]:[\\/]", source) and os.name != "nt":
                warnings.append({"id": ident, "reason": "other computer / Windows path"})
            elif urlsplit(source).scheme and not re.match(r"^[A-Za-z]:[\\/]", source):
                warnings.append({"id": ident, "reason": "external source, not checked"})
            elif not (root / source).exists():
                warnings.append({"id": ident, "reason": "source not found in current workspace"})
        except (OSError, ValueError, TypeError) as exc:
            errors.append({"file": path.name, "reason": type(exc).__name__})
    return {"read": len(list(records.glob("*.json"))), "errors": errors,
            "source_warnings": warnings, "exact_duplicate_candidates": [ids for ids in groups.values() if len(ids) > 1]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.getenv("MEMORY_DATA_DIR") or Path(__file__).resolve().parents[1] / "data"))
    parser.add_argument("--vault", type=Path, default=Path(os.getenv("AGRAV_ROOT") or Path(__file__).resolve().parents[3]))
    args = parser.parse_args()
    records = args.data_dir / "records"
    if not records.is_dir():
        parser.error("records directory does not exist")
    report = audit_records(records, args.vault.resolve())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("Read-only audit: no facts or vectors changed. Review candidates in the original records.")
    return int(bool(report["errors"]))

if __name__ == "__main__":
    raise SystemExit(main())
