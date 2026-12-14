"""AGrav: read-only audit and explicit regeneration of Obsidian folder indexes."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import posixpath
import re
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote

NAV = 'Навигация_каталогов'
MARK = '<!-- AGrav:generated-folder-index:v1 -->'
DOC_EXT = {'.md', '.pdf', '.docx', '.xlsx', '.pptx', '.canvas', '.txt', '.html'}
META = {'memory_id', 'hash', 'last_indexed'}
MAINT = '00_Система/Инструменты/Сборка_Мусора.md'
FM = re.compile(r'^---\s*\n(.*?)\n---[ \t]*(?:\n|$)', re.S)
WIKI = re.compile(r'!?\[\[([^\]\n]+)\]\]')
MD = re.compile(r'!?\[(?:\\.|[^\]\\\[\n])*\]\([ \t]*([^\n)]+)\)')


def sortkey(s):
    return s.encode('utf-16-be', 'surrogatepass')


def parent(s):
    return posixpath.dirname(s)


def basename(s):
    return posixpath.basename(s)


def safe(s):
    return re.sub(r'[<>:"/\\|?*#\[\]^]', '_', s).rstrip('. ')[:66] or 'Без имени'


def fnv(s):
    h = 2166136261
    for b in s.encode('utf-8'):
        h = ((h ^ b) * 16777619) & 0xffffffff
    return f'{h:08x}'


def label(s):
    return s.replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]')


def link(src, dst, title=None):
    path = quote(posixpath.relpath(dst, parent(src) or '.'), safe='/')
    return f'[{label(title if title is not None else basename(dst))}]({path})'


def inventory(root):
    # Include newly added non-ignored notes; never index ignored local data.
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z', '--cached', '--others', '--exclude-standard'])
    return {p for p in raw.decode('utf-8').split('\0') if p and (root / p).is_file()}


def is_visible(p):
    return not any(part.startswith('.') for part in PurePosixPath(p).parts)


def is_doc(p):
    return is_visible(p) and PurePosixPath(p).suffix.lower() in DOC_EXT and not p.startswith(NAV + '/')


def navigation(paths):
    direct, children = {}, {}
    def add(d):
        if d in direct:
            return
        direct[d], children[d] = [], []
        if d:
            add(parent(d))
            children[parent(d)].append(d)
    add('')
    for p in sorted((p for p in paths if is_doc(p)), key=sortkey):
        add(parent(p))
        direct[parent(p)].append(p)
    counts = collections.Counter(safe(basename(d)).lower() for d in direct if d)
    indexes = {d: (f'{NAV}/Папка — {safe(basename(d))}' + (f' · {fnv(d)}' if counts[safe(basename(d)).lower()] > 1 else '') + '.md') if d else f'{NAV}/AGrav — каталог.md' for d in direct}
    if len({v.lower() for v in indexes.values()}) != len(indexes):
        raise ValueError('Folder-index filename collision')
    result = {}
    for d in sorted(direct, key=sortkey):
        out = indexes[d]
        lines = [MARK, '# ' + (basename(d) if d else 'AGrav — каталог'), '', f'Физический каталог: `{d or "/"}`.', '', 'Это служебная навигационная заметка. Ссылки ниже отражают структуру каталогов, а не утверждают смысловую зависимость.', '']
        if d:
            lines += [f'Родитель: {link(out, indexes[parent(d)], basename(parent(d)) if parent(d) else "AGrav")}.', '']
        if re.search(r'(?:^|/)(?:distribution|handoff)(?:/|$)', d):
            lines += ['Служебный снимок установочного комплекта; содержимое сохраняется независимо от текущих оригиналов.', '']
        elif re.match(r'^(?:temp|cach|90_Архив)(?:/|$)', d):
            lines += ['Исторические или рабочие материалы; наличие ссылки не означает актуальность содержимого.', '']
        if children[d]:
            lines += ['## Подкаталоги', ''] + ['- ' + link(out, indexes[ch], basename(ch)) for ch in sorted(children[d], key=sortkey)] + ['']
        notes = [p for p in direct[d] if p.lower().endswith('.md')]
        attachments = [p for p in direct[d] if not p.lower().endswith('.md')]
        for title, files in [('Заметки', notes), ('Документы', attachments)]:
            if files:
                lines += ['## ' + title, ''] + ['- ' + link(out, p) for p in files] + ['']
        if not d:
            links = [(p, t) for p, t in [('README_AI.md', 'Инструкция AI'), (MAINT, 'Проверка связности и дублей')] if p in paths]
            if links:
                lines += ['## Правила и обслуживание', ''] + ['- ' + link(out, p, t) for p, t in links] + ['']
        result[out] = '\n'.join(lines).rstrip() + '\n'
    return result


def manage_navigation(root, expected, apply=False):
    actual = {p.relative_to(root).as_posix(): p for p in (root / NAV).glob('*.md')}
    changed, obsolete, protected = [], [], []
    for p, content in expected.items():
        f = root / p
        current = f.read_text(encoding='utf-8-sig') if f.exists() else None
        if current == content:
            continue
        if current is not None and not current.startswith(MARK):
            protected.append(p)
            continue
        changed.append(p)
        if apply:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(content, encoding='utf-8', newline='\n')
    for p, f in actual.items():
        if p not in expected:
            if f.read_text(encoding='utf-8-sig').startswith(MARK):
                obsolete.append(p)
                if apply:
                    f.unlink()
            else:
                protected.append(p)
    return {'changed': changed, 'obsolete': obsolete, 'protected': protected}


def normalized(text):
    # Keep domain metadata (manufacturer, URL, etc.); ignore only MemoryDB bookkeeping.
    text = text.lstrip('\ufeff')
    m = FM.match(text)
    if m:
        meta = '\n'.join(line for line in m[1].splitlines() if not (':' in line and line.split(':', 1)[0].strip() in META and not line.startswith((' ', '\t')))).strip()
        text = (('---\n' + meta + '\n---\n') if meta else '') + text[m.end():].lstrip('\ufeff')
    return text.strip()


def visible_text(text):
    text = FM.sub('', text, count=1)
    # Line-wise fence recognition avoids backtracking over an entire technical book.
    lines, fence = [], None
    for line in text.splitlines(keepends=True):
        m = re.match(r'^[ \t]{0,3}([`~]{3,})', line)
        if fence:
            if m and m[1][0] == fence[0] and len(m[1]) >= len(fence) and not line[m.end():].strip():
                fence = None
            continue
        if m and len(set(m[1])) == 1:
            fence = m[1]
            continue
        lines.append(line)
    text = re.sub(r'<!--.*?-->', '', ''.join(lines), flags=re.S)
    return re.sub(r'`[^`\n]+`', '', text)


def references(text):
    visible = visible_text(text)
    for m in WIKI.finditer(visible):
        yield 'wiki', m[1].split('|', 1)[0].strip()
    for m in MD.finditer(visible):
        target = re.sub(r'\s+["\'].*["\']\s*$', '', m[1].strip()).strip('<>')
        yield 'md', target


def audit(root, paths, expected):
    present = {p for p in paths if is_visible(p)}
    note_paths = sorted((p for p in present if p.lower().endswith('.md')), key=sortkey)
    dirs = {''}
    for p in present:
        d = parent(p)
        while d not in dirs:
            dirs.add(d)
            d = parent(d)
    names = collections.defaultdict(list)
    for p in present:
        names[basename(p)].append(p)
        if p.lower().endswith('.md'):
            names[basename(p)[:-3]].append(p)
    groups, problems, stubs, read_errors = collections.defaultdict(list), [], [], []
    mentions = []
    # Only unique explicit filenames, never a guess based on word similarity.
    unique = {n: ps[0] for n, ps in names.items() if len(set(ps)) == 1 and len(n) >= 12 and n.lower().endswith(tuple(DOC_EXT)) and not ps[0].startswith(NAV + '/')}
    # Search explicit names only in notes which contain a document-extension token.
    mention_rx = re.compile(r'(?<![\w.-])(?:' + '|'.join(re.escape(n) for n in sorted(unique, key=len, reverse=True)) + r')(?!(?:[\w-]|\.\w))') if unique else None
    extension_rx = re.compile(r'\.(?:md|pdf|docx|xlsx|pptx|canvas|txt|html)\b', re.I)
    adj, natural = collections.defaultdict(set), collections.defaultdict(set)
    text_count = 0
    def resolve(src, kind, raw):
        if not raw or raw.startswith('#'):
            return None, None
        if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', raw):
            if raw.lower().startswith('file:'):
                return None, 'local-file-uri'
            return None, None
        t = unquote(raw.split('#', 1)[0]).replace('\\', '/')
        if not t:
            return None, None
        opts = [posixpath.normpath(posixpath.join(parent(src), t.lstrip('/')))]
        if kind == 'wiki' or t.startswith('/'):
            opts.insert(0, posixpath.normpath(t.lstrip('/')))
        for p in opts:
            if p in present:
                return p, None
            if p + '.md' in present:
                return p + '.md', None
            if p in dirs:
                return None, 'directory-not-note'
        if kind == 'wiki' and '/' not in t:
            hit = sorted(set(names.get(t, [])))
            if len(hit) == 1:
                return hit[0], None
            if len(hit) > 1:
                return None, 'ambiguous'
        return None, 'missing'
    for p in note_paths:
        try:
            content = (root / p).read_text(encoding='utf-8-sig')
        except (OSError, UnicodeError) as e:
            read_errors.append({'path': p, 'error_type': type(e).__name__})
            continue
        text_count += 1
        if not p.startswith(NAV + '/'):
            body = normalized(content)
            groups[hashlib.sha256(body.encode('utf-8')).hexdigest()].append(p)
            if len(body) < 150:
                stubs.append(p)
        for kind, raw in references(content):
            target, problem = resolve(p, kind, raw)
            if problem:
                # Detailed target is only in the local, ignored report, never printed.
                problems.append({'source': p, 'kind': kind, 'reason': problem, 'target': raw})
            if target and target != p:
                adj[p].add(target); adj[target].add(p)
                if not p.startswith(NAV + '/') and not target.startswith(NAV + '/'):
                    natural[p].add(target); natural[target].add(p)
        if mention_rx and not p.startswith(NAV + '/') and '/GlobalTest/' not in p and not re.search(r'/(distribution|handoff)/', p):
            clean = MD.sub('', WIKI.sub('', visible_text(content)))
            if not extension_rx.search(clean):
                continue
            for name in set(mention_rx.findall(clean)):
                target = unique[name]
                if target != p and target not in adj[p]:
                    mentions.append({'source': p, 'target': target})
    covered = {p for p in present if is_doc(p)}
    start = f'{NAV}/AGrav — каталог.md'
    seen, queue = set(), [start] if start in present else []
    while queue:
        p = queue.pop()
        if p not in seen:
            seen.add(p)
            queue.extend(adj[p] - seen)
    dup = [ps for ps in groups.values() if len(ps) > 1]
    summary = {'read_markdown': text_count, 'read_errors': len(read_errors), 'docs': len(covered), 'expected_indexes': len(expected), 'unreachable_docs': len(covered - seen), 'isolated_notes': sum(not adj[p] for p in note_paths), 'notes_without_natural_links': sum(not natural[p] for p in note_paths if not p.startswith(NAV + '/')), 'duplicate_groups': len(dup), 'explicit_filename_mentions': len(mentions), 'possible_stubs': len(stubs), 'link_warnings': dict(collections.Counter(p['reason'] for p in problems))}
    # Only the two documented broken references in immutable October snapshots are exceptions.
    snapshot_root = '20_Проекты/Настройка_рабочего_места_LLM_агентов/'
    known_historical = {
        (snapshot_root + part + '/llm-workplace-kit/skills/error-investigation/SKILL.md',
         '../../Скиллы_ИИ.md')
        for part in ('distribution', 'handoff')
    }
    historical = [p for p in problems if (p['source'], p['target']) in known_historical and p['reason'] == 'missing']
    summary['known_historical_link_warnings'] = len(historical)
    summary['active_or_unreviewed_link_warnings'] = len(problems) - len(historical)
    return {'summary': summary, 'unreachable': sorted(covered - seen), 'isolated': [p for p in note_paths if not adj[p]], 'duplicate_groups': dup, 'notes_without_natural_links': [p for p in note_paths if not p.startswith(NAV + '/') and not natural[p]], 'explicit_filename_mentions': sorted(mentions, key=lambda x: (x['source'], x['target'])), 'possible_stubs': stubs, 'link_warnings': problems, 'read_errors': read_errors, 'hidden_markdown': sorted(p for p in paths if p.lower().endswith('.md') and not is_visible(p))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    ap.add_argument('--sync-navigation', action='store_true', help='Write only generated folder indexes; never edit original notes')
    ap.add_argument('--check-navigation', action='store_true', help='Fail if generated indexes are outdated or disconnected')
    ap.add_argument('--check-semantic-links', action='store_true', help='Fail on notes without topical links or unreviewed link warnings')
    ap.add_argument('--report', type=Path, help='JSON report path; default scratch/agrav-vault-audit.json')
    ap.add_argument('--print-duplicate-candidates', action='store_true', help='Print duplicate paths outside known snapshots/imports')
    args = ap.parse_args()
    root = args.root.resolve()
    paths = inventory(root)
    expected = navigation(paths)
    changes = manage_navigation(root, expected, args.sync_navigation)
    if args.sync_navigation:
        paths = inventory(root)
    result = audit(root, paths, expected)
    result['navigation'] = changes
    dest = args.report or root / 'scratch' / 'agrav-vault-audit.json'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result['summary'], ensure_ascii=False))
    print('Navigation:', {k: len(v) for k, v in changes.items()})
    if args.print_duplicate_candidates:
        for ps in result['duplicate_groups']:
            if not any('/GlobalTest/' in p or re.search(r'/(distribution|handoff)/', p) for p in ps):
                print('DUP:', json.dumps(ps, ensure_ascii=False))
    if args.check_navigation and (any(changes.values()) or result['summary']['unreachable_docs'] or result['summary']['read_errors'] or result['summary']['isolated_notes'] or result['hidden_markdown']):
        return 1
    if args.check_semantic_links and (result['summary']['notes_without_natural_links'] or result['summary']['active_or_unreviewed_link_warnings']):
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
