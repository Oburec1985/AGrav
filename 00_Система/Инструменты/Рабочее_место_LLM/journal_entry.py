"""Write one normalized project iteration to its explicitly selected journal.

No network, no automatic MemoryDB changes, no transcript ingestion.
"""
import argparse
import datetime as dt
import json
import os
import re
import tempfile
from pathlib import Path

from install_journal_rules import checked_path

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}\Z")
STATUS = {"готово", "частично", "заблокировано", "исследование"}
FIELDS = {"id", "timestamp", "title", "request", "done", "verification",
          "status", "next_step", "agrav", "memorydb", "decision"}
FM = re.compile(r"\A---\n.*?\n---[ \t]*\n", re.S)


def clean(data, key, required=True, limit=1200):
    value = data.get(key, "")
    if not isinstance(value, str) or "\n" in value or "\r" in value or "<!--" in value or "-->" in value:
        raise ValueError(f"{key}: expected one concise line, not a transcript")
    value = value.strip()
    if (required and not value) or len(value) > limit:
        raise ValueError(f"{key}: missing or too long")
    return value


def render(data):
    if not isinstance(data, dict) or set(data) - FIELDS:
        raise ValueError("Unexpected entry fields")
    key = clean(data, "id", limit=96)
    if not ID.fullmatch(key):
        raise ValueError("Invalid stable iteration ID")
    timestamp = clean(data, "timestamp", limit=40)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", timestamp):
        dt.date.fromisoformat(timestamp)
        when = timestamp
    else:
        date = dt.datetime.fromisoformat(timestamp)
        if date.tzinfo is None or date.utcoffset() is None:
            raise ValueError("Timestamp must have a known timezone offset, or use date only")
        when = date.isoformat(timespec="minutes").replace("T", " ")
    title = clean(data, "title", limit=150)
    status = clean(data, "status", limit=32)
    if status not in STATUS:
        raise ValueError("Invalid status")
    result = [f"<!-- AGrav:iteration:{key}:begin -->", f"## {when} — {title}", "",
              "**Запрос:** " + clean(data, "request"),
              "**Сделано:** " + clean(data, "done"),
              "**Проверка:** " + clean(data, "verification"),
              "**Статус:** " + status]
    step = clean(data, "next_step", required=status in {"частично", "заблокировано"})
    if step:
        result.append("**Следующий шаг:** " + step)
    decision = clean(data, "decision", required=False)
    if decision:
        result.append("**Решение/ограничение:** " + decision)
    result.extend(["**Следы:** AGrav — " + clean(data, "agrav", limit=400) +
                   "; MemoryDB — " + clean(data, "memorydb", limit=400) + ".",
                   f"<!-- AGrav:iteration:{key}:end -->"])
    return key, "\n".join(result)


def update(existing, data):
    key, block = render(data)
    begin, end = f"<!-- AGrav:iteration:{key}:begin -->", f"<!-- AGrav:iteration:{key}:end -->"
    n, m = existing.count(begin), existing.count(end)
    if n != m or n > 1:
        raise ValueError("Duplicate or incomplete entry markers")
    if n:
        a, b = existing.index(begin), existing.index(end)
        if b < a:
            raise ValueError("Reversed entry markers")
        return existing[:a] + block + existing[b + len(end):]
    fm = FM.match(existing)
    start = fm.end() if fm else 0
    title = re.search(r"(?m)^# [^\n]+(?:\n|$)", existing[start:])
    if not title:
        raise ValueError("Canonical journal needs a level-one heading")
    pos = start + title.end()
    return existing[:pos].rstrip("\n") + "\n\n" + block + "\n\n" + existing[pos:].lstrip("\n")


def write_entry(root, relative, data, mode, create=False):
    if not root.is_dir():
        raise ValueError("Project directory does not exist")
    file = checked_path(root.resolve(), relative)
    if not file.name.lower().endswith(".md"):
        raise ValueError("Journal must be Markdown")
    if not file.exists() and not create:
        raise ValueError("Existing canonical journal required; use --create only if none exists")
    old = file.read_bytes() if file.exists() else None
    bom = b"\xef\xbb\xbf" if old and old.startswith(b"\xef\xbb\xbf") else b""
    text = old.decode("utf-8-sig") if old is not None else "# Журнал итераций проекта\n"
    newline = "\r\n" if "\r\n" in text else "\n"
    desired = bom + update(text.replace("\r\n", "\n"), data).replace("\n", newline).encode("utf-8")
    if desired == old:
        return "unchanged"
    if mode == "check":
        return "missing-or-different"
    if mode != "apply":
        return "would-update"
    file.parent.mkdir(parents=True, exist_ok=True)
    lock = file.with_name(file.name + ".agrav-write.lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    tmp = None
    try:
        if (file.read_bytes() if file.exists() else None) != old:
            raise ValueError("Journal changed concurrently; read again and reconcile")
        with tempfile.NamedTemporaryFile(dir=file.parent, prefix=".agrav-", delete=False) as out:
            tmp = Path(out.name)
            out.write(desired)
            out.flush()
            os.fsync(out.fileno())
        if file.exists():
            os.chmod(tmp, file.stat().st_mode & 0o777)
        os.replace(tmp, file)
        if file.read_bytes() != desired:
            raise IOError("Journal readback failed")
        return "written"
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()
        lock.unlink()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--journal", required=True)
    p.add_argument("--entry-json", required=True, type=Path)
    p.add_argument("--create", action="store_true")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--check", action="store_true")
    a = p.parse_args()
    try:
        data = json.loads(a.entry_json.read_text(encoding="utf-8-sig"))
        result = write_entry(a.project.resolve(), a.journal, data,
                             "apply" if a.apply else "check" if a.check else "plan", a.create)
        print(result)
        return int(a.check and result != "unchanged")
    except (OSError, ValueError) as e:
        p.error(str(e))


if __name__ == "__main__":
    raise SystemExit(main())
