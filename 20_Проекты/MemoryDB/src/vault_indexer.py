import os
import sys
import re
import uuid
import hashlib
import yaml
import builtins
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Tuple

# Настройка безопасного вывода в консоль для предотвращения UnicodeEncodeError на Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

def safe_print(*args, **kwargs):
    file = kwargs.get('file', sys.stdout)
    enc = getattr(file, 'encoding', 'utf-8') or 'utf-8'
    new_args = []
    for a in args:
        if isinstance(a, str):
            new_args.append(a.encode(enc, errors='replace').decode(enc))
        else:
            new_args.append(a)
    builtins.print(*new_args, **kwargs)

print = safe_print

from src.database import MemoryDatabase
from src.config import BASE_DIR

# Директории для сканирования (относительно AGrav root)
AGRAV_ROOT = Path(os.getenv("AGRAV_ROOT") or BASE_DIR.parent.parent) # d:\works\AGrav
FOLDERS_TO_SCAN = [
    "00_Система",
    "10_Работа",
    "10_Теория_и_Методы",
    "15_Дом",
    "20_Проекты",
    "30_Библиотека"
]

EXCLUDE_DIRS = {
    "cach",
    "temp",
    "scratch",
    "MemoryDB",  # Исключаем сам проект базы данных
    ".git",
    ".obsidian",
    "distribution", "handoff", "01_Персональные_Данные", "Навигация_каталогов"
}

EXCLUDE_FILE_STEMS = {'github-recovery-codes'}  # Never read or embed local recovery codes.

class VaultIndexer:
    def __init__(self, db: MemoryDatabase):
        self.db = db
        self.root_path = Path(AGRAV_ROOT).resolve()

    def get_project_context(self, file_path: Path) -> str:
        """Определяет проектный контекст на основе пути к файлу."""
        relative_path = file_path.relative_to(self.root_path)
        parts = relative_path.parts
        
        if not parts:
            return "global"
            
        first_dir = parts[0]
        if first_dir == "20_Проекты" and len(parts) > 1:
            return parts[1]
        elif first_dir == "10_Работа" and len(parts) > 1:
            return parts[1]
        elif first_dir == "15_Дом" and len(parts) > 1:
            return parts[1]
            
        return first_dir

    def calculate_hash(self, text: str) -> str:
        """Вычисляет MD5-хэш текста."""
        return hashlib.md5(text.encode("utf-8", errors="ignore")).hexdigest()

    def parse_markdown_file(self, file_path: Path) -> Tuple[Dict[str, Any], str, str]:
        """Парсит markdown файл, извлекая frontmatter и остальное содержимое."""
        with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
            content = f.read()

        frontmatter = {}
        markdown_content = content

        # Регулярное выражение для поиска YAML frontmatter в начале файла
        match = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", content, re.DOTALL)
        if match:
            yaml_block = match.group(1)
            markdown_content = content[match.end():]
            try:
                frontmatter = yaml.safe_load(yaml_block) or {}
                if not isinstance(frontmatter, dict):
                    raise ValueError("frontmatter must be a mapping")
            except Exception as e:
                raise ValueError(f"Invalid frontmatter in {file_path}") from e
        elif content.startswith("---\n") or content.startswith("---\r\n"):
            raise ValueError(f"Unclosed frontmatter in {file_path}")

        return frontmatter, markdown_content, content

    def update_file_frontmatter(self, file_path: Path, frontmatter: Dict[str, Any], markdown_content: str, original_content: str):
        """Безопасно записывает обновленный frontmatter обратно в файл, сохраняя переносы строк."""
        # Сериализуем frontmatter
        yaml_block = yaml.dump(frontmatter, allow_unicode=True, sort_keys=False).strip()
        line_ending = "\r\n" if "\r\n" in original_content else "\n"
        
        yaml_block = yaml_block.replace("\n", line_ending)
        new_content = f"---{line_ending}{yaml_block}{line_ending}---{line_ending}{markdown_content}"
        
        # Перезаписываем файл
        with open(file_path, "w", encoding="utf-8", newline="") as f:
            f.write(new_content)

    def chunk_markdown(self, content: str, max_chunk_chars: int = 3000) -> List[Dict[str, str]]:
        """Разбивает текст заметки на логические чанки по markdown-заголовкам."""
        lines = content.splitlines()
        raw_chunks = []
        current_header = "Введение"
        current_chunk_lines = []

        for line in lines:
            # Ищем заголовки Markdown (# , ## , ### и т.д.)
            match = re.match(r"^(#{1,6})\s+(.*)$", line)
            if match:
                if current_chunk_lines:
                    raw_chunks.append({
                        "heading": current_header,
                        "text": "\n".join(current_chunk_lines).strip()
                    })
                current_header = match.group(2).strip()
                current_chunk_lines = [line]
            else:
                current_chunk_lines.append(line)

        if current_chunk_lines:
            raw_chunks.append({
                "heading": current_header,
                "text": "\n".join(current_chunk_lines).strip()
            })

        # Дробление слишком больших чанков по параграфам
        final_chunks = []
        for rc in raw_chunks:
            text = rc["text"]
            if len(text) <= max_chunk_chars:
                final_chunks.append(rc)
            else:
                paragraphs = text.split("\n\n")
                sub_chunk_lines = []
                sub_idx = 1
                for p in paragraphs:
                    # Оцениваем размер при добавлении параграфа
                    current_len = sum(len(x) + 2 for x in sub_chunk_lines) + len(p)
                    if current_len > max_chunk_chars:
                        if sub_chunk_lines:
                            final_chunks.append({
                                "heading": f"{rc['heading']} (часть {sub_idx})",
                                "text": "\n\n".join(sub_chunk_lines).strip()
                            })
                            sub_idx += 1
                        sub_chunk_lines = [p]
                    else:
                        sub_chunk_lines.append(p)
                if sub_chunk_lines:
                    final_chunks.append({
                        "heading": f"{rc['heading']} (часть {sub_idx})",
                        "text": "\n\n".join(sub_chunk_lines).strip()
                    })

        return final_chunks

    def sync(self, dry_run: bool = False) -> Dict[str, Any]:
        """Reconcile the derived note index. Never remove stale entries after an incomplete scan."""
        roots = [self.root_path / folder for folder in FOLDERS_TO_SCAN]
        if not self.root_path.is_dir() or not (self.root_path / "README_AI.md").is_file() or not any(p.is_dir() for p in roots):
            raise ValueError("AGRAV_ROOT must point to an existing AGrav vault with README_AI.md and knowledge folders")
        indexed = self.db.get_note_index_state()
        counts = dict(created=0, updated=0, skipped=0, deleted=0, errors=0)
        found = []
        def scan_error(exc):
            counts["errors"] += 1
            print(f"[SCAN ERROR] {exc}", file=sys.stderr)
        for folder in roots:
            if not folder.is_dir():
                continue
            for root, dirs, files in os.walk(folder, onerror=scan_error):
                dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith(".") and not (Path(root) / d).is_symlink())
                for name in sorted(files):
                    file = Path(root) / name
                    if (name.lower().endswith(".md") and not name.startswith(".")
                        and file.stem.casefold() not in EXCLUDE_FILE_STEMS
                        and not file.is_symlink()):
                        found.append(file)
        # Read all note identities before any mutations, so copied YAML cannot overwrite another note.
        prepared, owners, active = [], {}, set()
        for file in found:
            try:
                meta, body, original = self.parse_markdown_file(file)
                if meta.get("agrav_index") is False:
                    counts["skipped"] += 1
                    continue
                mid = meta.get("memory_id")
                if mid:
                    mid = str(uuid.UUID(str(mid)))
                    owners.setdefault(mid, []).append(file)
                    active.add(mid)
                prepared.append((file, meta, body, original, mid))
            except Exception as exc:
                counts["errors"] += 1
                print(f"[READ ERROR] {file}: {exc}", file=sys.stderr)
        collisions = {mid for mid, files in owners.items() if len(files) > 1}
        for mid in sorted(collisions):
            counts["errors"] += 1
            print(f"[DUPLICATE NOTE ID] {mid}: {owners[mid]}", file=sys.stderr)
        for file, meta, body, original, mid in prepared:
            if mid in collisions:
                continue
            rel = file.relative_to(self.root_path).as_posix()
            try:
                is_new = mid is None
                mid = mid or str(uuid.uuid4())
                active.add(mid)
                digest = self.calculate_hash(body)
                chunks = [c for c in self.chunk_markdown(body) if c["text"].strip()]
                for chunk in chunks:
                    chunk["project_context"] = self.get_project_context(file)
                expected_ids = {str(uuid.uuid5(uuid.UUID(mid), f"chunk_{i}")) for i in range(len(chunks))}
                state = indexed.get(mid)
                # Frontmatter alone is not evidence that the derived index exists or has the right path.
                if (not is_new and meta.get("hash") == digest and
                    ((not chunks and state is None) or
                     (state and state["paths"] == {rel} and state["hashes"] == {digest} and state["ids"] == expected_ids))):
                    counts["skipped"] += 1
                    continue
                if not dry_run:
                    if not self.db.save_note_chunks(mid, rel, digest, chunks):
                        raise RuntimeError("note index write failed")
                    meta.update(memory_id=mid, hash=digest, last_indexed=datetime.utcnow().isoformat())
                    self.update_file_frontmatter(file, meta, body, original)
                counts["created" if is_new else "updated"] += 1
            except Exception as exc:
                counts["errors"] += 1
                print(f"[INDEX ERROR] {rel}: {exc}", file=sys.stderr)
        # No destructive reconciliation after read/index errors or an unexpectedly empty vault.
        counts["cleanup_skipped"] = bool(counts["errors"] or not found)
        if not counts["cleanup_skipped"]:
            for mid in sorted(set(indexed) - active):
                if dry_run or self.db.delete_note_chunks(mid):
                    counts["deleted"] += 1
                else:
                    counts["errors"] += 1
        print(f"Vault sync: {counts}")
        return counts

if __name__ == "__main__":
    db = MemoryDatabase()
    indexer = VaultIndexer(db)
    indexer.sync()
