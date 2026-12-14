"""Build a current portable kit from tracked, canonical AGrav sources.
Historical distribution/handoff snapshots remain unchanged. No vault contents or data.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

PROJECT = '20_Проекты/Настройка_рабочего_места_LLM_агентов'
SKILLS = '00_Система/skills'
MEMORY = '20_Проекты/MemoryDB'
WORK = '00_Система/Инструменты/Рабочее_место_LLM'
HIST = PROJECT + '/distribution/llm-workplace-kit'
SOURCE = '00_Система/skills/project-iteration-log/SKILL.md'

def read(root, rel):
    return (root / rel).read_text(encoding='utf-8-sig')

def strip_memory_metadata(text):
    # Retain skill name/description, remove only vault indexing metadata.
    m = re.match(r'^---\n(.*?)\n---\n', text, flags=re.S)
    if not m:
        return text
    lines = [line for line in m[1].splitlines()
             if not re.match(r'^(memory_id|hash|last_indexed):', line)]
    return ('---\n' + '\n'.join(lines) + '\n---\n' if lines else '') + text[m.end():]

def portable(text):
    # Only known installation roots; preserve project examples and historical facts.
    for source, token in (
        (r'C:\Users\User\AppData\Local\Programs\Python\Python314\python.exe', '{{PYTHON_EXE}}'),
        (r'D:\works\windev-v3.9', '{{ORIGINAL_RECORDER_ROOT}}'),
        (r'D:\works\OburecGH', '{{OBURECGH_ROOT}}'),
        (r'D:\LLMWorkplace\MemoryDB', '{{MEMORYDB_ROOT}}'),
        (r'D:\works\AGrav', '{{AGRAV_ROOT}}'),
        ('d:/works/AGrav', '{{AGRAV_ROOT_FWD}}'),
    ):
        text = re.sub(re.escape(source), lambda _: token, text, flags=re.I)
    return text

def build(root, dest):
    if dest.exists():
        raise ValueError('Output already exists; choose a fresh directory')
    tracked = set(subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z']).decode().split('\0'))
    # Copy only explicitly allowed historical scaffolding; canonical runtime and skills replace it.
    manifest = json.loads(read(root, HIST + '/manifest.json'))
    payload = {}
    def put(name, text):
        payload[name] = text.encode('utf-8')
    for rel in ('README.md','scripts/install.ps1','scripts/verify.ps1','scripts/smoke_mcp.py'):
        put(rel, read(root, HIST + '/' + rel))
    for rel in ('Пошаговая_установка.md', 'Промт_установка.md'):
        put(rel, strip_memory_metadata(read(root, PROJECT + '/Приложения/' + rel)))
    names = sorted({p.split('/')[2] for p in tracked if p.startswith(SKILLS + '/') and p.endswith('/SKILL.md') and p.count('/') == 3})
    for p in sorted(tracked):
        if not p.startswith(SKILLS + '/'):
            continue
        rel = p[len(SKILLS)+1:]
        if rel.split('/')[0] in names and Path(rel).suffix.lower() in {'.md', '.yaml', '.py'}:
            put('skills/' + rel, portable(strip_memory_metadata(read(root, p))))
    for p in sorted(tracked):
        if p.startswith(MEMORY + '/src/') and Path(p).suffix == '.py':
            put('memorydb/' + p[len(MEMORY)+1:], read(root, p))
    put('memorydb/requirements.txt', read(root, MEMORY + '/requirements.txt'))
    for name in ('README.md', 'architecture.md', 'llm_memory_instructions.md'):
        put('memorydb/docs/' + name, portable(strip_memory_metadata(read(root, MEMORY + '/docs/' + name))))
    # Cross-harness installer can be used after installation or on the target project.
    for name in ('install_journal_rules.py','test_install_journal_rules.py','journal_entry.py','test_journal_entry.py'):
        put('scripts/' + name, read(root, WORK + '/' + name))
    put('templates/AGENTS.md', '# Project agent rules\n\nRead the current project-iteration-log contract before each project task and record the normalized request, actual result, date, verification and status in one project journal before replying. This is mandatory even without MCP. Use scripts/install_journal_rules.py to install the canonical contract in the selected project rules.\n')
    install = payload['scripts/install.ps1'].decode()
    install = install.replace("'00_Система/Оглавление.md', '00_Система/Скиллы_ИИ.md'", "'00_Система/Оглавление.md', '00_Система/Состояние_работ.md', '00_Система/Скиллы_ИИ.md'")
    install = install.replace("4. Запишите проверенные выводы в проектный журнал, индекс и [[90_Архив/История_изменений]]; синхронизируйте MemoryDB после обновления заметок.", "4. Для каждой итерации обязателен [[00_Система/skills/project-iteration-log/SKILL]]: один журнал, дата, нормализованный запрос, сделано, проверка, статус. Недоступность MCP не отменяет журнал. В AGrav и MemoryDB оставлять только краткие следы со ссылкой.")
    install = install.replace("Write-Host 'Restart Codex after changing config.toml.'", "Write-Host 'Restart the harness after changing its configuration.'\nWrite-Host \"Install mandatory project rules: python $(Join-Path $PSScriptRoot 'install_journal_rules.py') --vault $VaultRoot --project <project> --harness all --apply\"")
    # Keep one portable contract, and route it through a mandatory entry point in the new vault.
    install = install.replace("$skillRows = [Collections.Generic.List[string]]::new()", "$skillRows = [Collections.Generic.List[string]]::new()\n$skillRows.Add('For every project iteration, project-iteration-log is mandatory regardless of harness.')")
    put('scripts/install.ps1', install)
    smoke = payload['scripts/smoke_mcp.py'].decode().replace('assert len(names) == 8, names', 'assert {"memorydb_status", "save_memory_fact", "search_memory_facts", "list_memory_facts", "delete_memory_fact", "sync_vault_notes", "search_vault_notes", "sync_original_recorder_sources", "search_original_recorder_sources", "get_related_project_facts"} <= names, names')
    smoke = smoke.replace('assert "успешно" in content(result), result\n                result = await session.call_tool("search_vault_notes"', 'assert "ошибки: 0" in content(result) and "очистка пропущена: False" in content(result), result\n                result = await session.call_tool("search_vault_notes"')
    smoke = smoke.replace('notes.mkdir(parents=True)', 'notes.mkdir(parents=True)\n        (vault / "README_AI.md").write_text("# AGrav smoke vault\\n", "utf-8")')
    smoke = smoke.replace('AGRAV_ROOT=str(vault), PYTHONIOENCODING="utf-8")', 'AGRAV_ROOT=str(vault), MEMORY_DB_PATH=str(Path(scratch) / "data" / "memory_store.db"), PYTHONIOENCODING="utf-8")')
    put('scripts/smoke_mcp.py', smoke)
    put('README.md', '# Current LLM workplace kit\n\nGenerated from current canonical skills and MemoryDB source. Historical October kit is not updated in place. Windows installer and MCP verification are included. First run the isolated smoke test; then check the actual harness with a disposable project and the mandatory journal contract. See Пошаговая_установка.md and Промт_установка.md. Use scripts/install_journal_rules.py --vault <installed-vault> --project <project> --harness all --apply to connect project rules. The optional scripts/journal_entry.py writes one explicit normalized entry and supports idempotent retry/readback. No personal data or production memory included.\n')
    manifest.update(schemaVersion=2, skillCount=len(names), sourceCommit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),
                    journalContract=SOURCE, files={name:hashlib.sha256(data).hexdigest() for name,data in sorted(payload.items())})
    put('manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    dest.mkdir(parents=True)
    for name,data in payload.items():
        path=dest/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    for name,digest in manifest['files'].items():
        assert hashlib.sha256((dest/name).read_bytes()).hexdigest()==digest
    assert len(names)==len(list((dest/'skills').glob('*/SKILL.md')))
    archive=dest.with_suffix('.zip')
    if archive.exists():
        raise ValueError('Archive already exists')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for name in sorted(payload):
            z.write(dest/name,name)
    print(json.dumps({'skills':len(names),'files':len(payload),'source':manifest['sourceCommit'],'zip':str(archive)},ensure_ascii=False))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    build(a.root.resolve(),a.output.resolve())

if __name__=='__main__':
    main()
