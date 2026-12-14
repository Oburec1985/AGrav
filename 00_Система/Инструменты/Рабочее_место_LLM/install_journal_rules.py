"""Install the AGrav journal contract into explicitly selected project rules."""
import argparse
import hashlib
import posixpath
import re
from pathlib import Path, PurePosixPath
from urllib.parse import quote

BEGIN = '<!-- AGrav:iteration-log:begin -->'
END = '<!-- AGrav:iteration-log:end -->'
GENERATED = '<!-- AGrav:generated-iteration-log -->'
SOURCE = '00_Система/skills/project-iteration-log/SKILL.md'
COPY = '.agents/agrav/project-iteration-log.md'
FILES = {'agents': 'AGENTS.md', 'claude': 'CLAUDE.md', 'gemini': 'GEMINI.md',
         'cursor': '.cursor/rules/agrav-iteration-log.mdc'}


def checked_path(root, name):
    p = PurePosixPath(name.replace('\\', '/'))
    if p.is_absolute() or '..' in p.parts or ':' in str(p) or not p.parts or any('\n' in x or '\r' in x for x in p.parts):
        raise ValueError(f'Not a project-relative path: {name}')
    target = root.joinpath(*p.parts)
    for x in [target, *target.parents]:
        if x == root:
            break
        if x.is_symlink():
            raise ValueError(f'Symlink not supported: {x}')
    if not target.resolve().is_relative_to(root):
        raise ValueError(f'Path outside project: {name}')
    return target


def portable(source, vault_url):
    body = re.sub(r'^---\r?\n.*?\r?\n---\r?\n', '', source, count=1, flags=re.S)
    def adapt(m):
        path, sep, fragment = m[1].partition('#')
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(SOURCE), path))
        if resolved.startswith('../'):
            raise ValueError('Contract link leaves vault')
        return '](' + vault_url.rstrip('/') + '/' + quote(resolved, safe='/') + (sep + quote(fragment, safe='-') if sep else '') + ')'
    body = re.sub(r'\]\(((?:\.\.?/)[^)\n]+)\)', adapt, body)
    digest = hashlib.sha256(source.encode('utf-8')).hexdigest()
    return f'{GENERATED}\n<!-- Canonical source SHA256: {digest} -->\n\n' + body.strip() + '\n'


def patch(text, block):
    starts, ends = text.count(BEGIN), text.count(END)
    if starts != ends or starts > 1:
        raise ValueError('Malformed or duplicate managed block')
    if starts:
        a, b = text.index(BEGIN), text.index(END)
        if b < a:
            raise ValueError('Reversed managed block')
        return text[:a] + block + text[b + len(END):]
    return text + ('\n\n' if text and not text.endswith('\n\n') else '') + block + '\n'


def plan(root, source, names, journal=None, vault_url='https://github.com/Oburec1985/AGrav/blob/main'):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError('Project root must exist')
    if journal:
        checked_path(root, journal)
    target = checked_path(root, COPY)
    previous = target.read_bytes() if target.exists() else None
    if previous is not None and not previous.startswith(GENERATED.encode('utf-8')):
        raise ValueError('Refusing to overwrite unmanaged contract copy')
    desired = portable(source, vault_url).encode('utf-8')
    result = {target: (previous, desired)}
    for name in sorted(set(names)):
        f = checked_path(root, name)
        if f == target:
            raise ValueError('Instruction file conflicts with contract copy')
        raw = f.read_bytes() if f.exists() else None
        bom = b'\xef\xbb\xbf' if raw and raw.startswith(b'\xef\xbb\xbf') else b''
        original = (raw or b'').decode('utf-8-sig')
        newline = '\r\n' if '\r\n' in original else '\n'
        original = original.replace('\r\n', '\n')
        if name == FILES['cursor']:
            if not original:
                original = '---\ndescription: AGrav project iteration journal\nalwaysApply: true\n---\n'
            elif not re.search(r'(?m)^alwaysApply:\s*true\s*
        block = (BEGIN + '\nОбязательно для каждой проектной итерации в любом харнессе: '
                 f'прочитать {COPY} до работы; перед финальным ответом сохранить датированную запись '
                 'в единственном журнале проекта: нормализованный запрос с контекстом, сделано, '
                 'проверка, статус. Недоступность AGrav/MCP не отменяет журнал.\n')
        if journal:
            block += f'Существующий канонический журнал проекта: {journal}. Не создавать второй.\n'
        block += END
        result[f] = (raw, bom + patch(original, block).replace('\n', newline).encode('utf-8'))
    return {f: (old, new) for f, (old, new) in result.items() if old != new}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True, type=Path)
    ap.add_argument('--vault', type=Path, default=Path(__file__).resolve().parents[3])
    ap.add_argument('--harness', choices=[*FILES, 'all'], action='append')
    ap.add_argument('--instruction-file', action='append', default=[])
    ap.add_argument('--journal', help='Existing canonical journal path relative to project')
    ap.add_argument('--vault-url', default='https://github.com/Oburec1985/AGrav/blob/main')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = ap.parse_args()
    root, vault = args.project.resolve(), args.vault.resolve()
    if root == vault:
        ap.error('AGrav already uses its canonical root rules; select an external project')
    choices = args.harness or ([] if args.instruction_file else ['agents'])
    names = list(FILES.values()) if 'all' in choices else [FILES[h] for h in choices]
    names += args.instruction_file
    try:
        source = (vault / SOURCE).read_text(encoding='utf-8-sig')
        changes = plan(root, source, names, args.journal, args.vault_url)
        for path, (old, new) in changes.items():
            print(('UPDATE ' if old is not None else 'CREATE ') + path.relative_to(root).as_posix())
        if args.apply:
            # Refuse concurrent changes before any writes.
            for path, (old, _) in changes.items():
                if (path.read_bytes() if path.exists() else None) != old:
                    raise ValueError(f'Concurrent modification: {path}')
            for path, (_, new) in changes.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(new)
        print(f'{len(changes)} planned changes; mode=' + ('apply' if args.apply else 'check' if args.check else 'dry-run'))
        return int(args.check and bool(changes))
    except (OSError, ValueError) as e:
        ap.error(str(e))


if __name__ == '__main__':
    raise SystemExit(main())
, original.split('---', 2)[1] if original.startswith('---') and original.count('---') >= 2 else ''):
                raise ValueError('Existing Cursor rule must be alwaysApply: true; inspect it before updating')
        block = (BEGIN + '\nОбязательно для каждой проектной итерации в любом харнессе: '
                 f'прочитать {COPY} до работы; перед финальным ответом сохранить датированную запись '
                 'в единственном журнале проекта: нормализованный запрос с контекстом, сделано, '
                 'проверка, статус. Недоступность AGrav/MCP не отменяет журнал.\n')
        if journal:
            block += f'Существующий канонический журнал проекта: {journal}. Не создавать второй.\n'
        block += END
        result[f] = (raw, bom + patch(original, block).replace('\n', newline).encode('utf-8'))
    return {f: (old, new) for f, (old, new) in result.items() if old != new}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True, type=Path)
    ap.add_argument('--vault', type=Path, default=Path(__file__).resolve().parents[3])
    ap.add_argument('--harness', choices=[*FILES, 'all'], action='append')
    ap.add_argument('--instruction-file', action='append', default=[])
    ap.add_argument('--journal', help='Existing canonical journal path relative to project')
    ap.add_argument('--vault-url', default='https://github.com/Oburec1985/AGrav/blob/main')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = ap.parse_args()
    root, vault = args.project.resolve(), args.vault.resolve()
    if root == vault:
        ap.error('AGrav already uses its canonical root rules; select an external project')
    choices = args.harness or ([] if args.instruction_file else ['agents'])
    names = list(FILES.values()) if 'all' in choices else [FILES[h] for h in choices]
    names += args.instruction_file
    try:
        source = (vault / SOURCE).read_text(encoding='utf-8-sig')
        changes = plan(root, source, names, args.journal, args.vault_url)
        for path, (old, new) in changes.items():
            print(('UPDATE ' if old is not None else 'CREATE ') + path.relative_to(root).as_posix())
        if args.apply:
            # Refuse concurrent changes before any writes.
            for path, (old, _) in changes.items():
                if (path.read_bytes() if path.exists() else None) != old:
                    raise ValueError(f'Concurrent modification: {path}')
            for path, (_, new) in changes.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(new)
        print(f'{len(changes)} planned changes; mode=' + ('apply' if args.apply else 'check' if args.check else 'dry-run'))
        return int(args.check and bool(changes))
    except (OSError, ValueError) as e:
        ap.error(str(e))


if __name__ == '__main__':
    raise SystemExit(main())
