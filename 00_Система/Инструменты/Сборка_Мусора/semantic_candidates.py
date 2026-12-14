"""Read the whole tracked vault, produce review candidates without changing original notes.

Lexical resemblance is evidence for review, not semantic equivalence.
Report contains paths, not note bodies or source URLs.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import re
from kb_maintenance import inventory, is_visible, normalized, NAV

def scope(path):
    if re.search(r'/(distribution|handoff)/', path):
        return "snapshot"
    if "/GlobalTest/" in path:
        return "vendor-import"
    if path.startswith(("90_Архив/", "temp/", "cach/", "scratch/")) or "/cach/" in path:
        return "history-or-work"
    return "active"

def audit(root, paths):
    groups, titles, sources = defaultdict(list), defaultdict(list), defaultdict(list)
    shingles, skipped, empty, scopes = {}, [], [], Counter()
    read = 0
    for p in sorted(paths):
        if not p.lower().endswith(".md") or not is_visible(p) or p.startswith(NAV + "/"):
            continue
        category = scope(p)
        scopes[category] += 1
        try:
            text = (root / p).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            skipped.append(p)
            continue
        read += 1
        norm = normalized(text)
        if not norm:
            empty.append(p)
            continue
        groups[hashlib.sha256(norm.encode()).hexdigest()].append(p)
        body = re.sub(r'^---\n.*?\n---\n', '', text, count=1, flags=re.S)
        title = re.search(r'^#\s+(.+)$', body, re.M)
        if title:
            key = " ".join(title[1].casefold().split())
            if key and len(key) >= 8:
                titles[key].append(p)
        if category == "vendor-import":
            url = re.search(r'^URL:\s*(https?://\S+)', text, re.M)
            if url:
                sources[hashlib.sha256(url[1].rstrip('/').encode()).hexdigest()].append(p)
        if category == "active":
            words = re.findall(r'[\w-]+', norm.casefold())
            if 30 <= len(words) <= 20000:
                shingles[p] = set(zip(words, words[1:], words[2:]))
    near = []
    # Inverted index; common shingles carry little evidence and are ignored as selectors.
    by = defaultdict(list)
    for p, ss in shingles.items():
        for sh in ss:
            by[sh].append(p)
    pairs = Counter()
    for ps in by.values():
        if 2 <= len(ps) <= 25:
            pairs.update(itertools.combinations(sorted(ps), 2))
    for (a, b), overlap in pairs.items():
        if overlap < 20:
            continue
        aa, bb = shingles[a], shingles[b]
        shared = len(aa & bb)
        score = shared / len(aa | bb)
        contain = shared / min(len(aa), len(bb))
        if score >= .6 or contain >= .85:
            near.append({"a": a, "b": b, "jaccard": round(score, 3), "containment": round(contain, 3)})
    exact = [ps for ps in groups.values() if len(ps) > 1]
    return {"read": read, "read_errors": skipped, "scopes": dict(scopes), "empty": empty,
            "exact_duplicate_groups": exact,
            "duplicate_group_scopes": dict(Counter("+".join(sorted({scope(p) for p in g})) for g in exact)),
            "same_title_candidates": [ps for ps in titles.values() if len(ps) > 1 and not all(scope(p) == "snapshot" for p in ps)],
            "same_vendor_source_candidates": [ps for ps in sources.values() if len(ps) > 1],
            "near_duplicate_candidates": sorted(near, key=lambda x: (-x["jaccard"], -x["containment"], x["a"], x["b"]))}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    result = audit(root, inventory(root))
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:len(v) if isinstance(v,list) else v for k,v in result.items()},ensure_ascii=False))
    for item in result["near_duplicate_candidates"][:25]:
        print("NEAR:",json.dumps(item,ensure_ascii=False))
    for paths in result["exact_duplicate_groups"]:
        if all(scope(p) == "active" for p in paths):
            print("ACTIVE_DUP:",json.dumps(paths,ensure_ascii=False))
    return int(bool(result["read_errors"]))

if __name__ == "__main__":
    raise SystemExit(main())
