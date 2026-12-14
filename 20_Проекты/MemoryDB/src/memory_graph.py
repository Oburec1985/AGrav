"""Build a bounded fact graph from canonical MemoryDB JSON records.

Project and tag nodes are derived from record metadata; the graph is rebuilt on
request so external JSON edits are visible without touching Qdrant. Only the
selected neighborhood is returned to the caller.
"""
import json
from collections import defaultdict
from pathlib import Path


def related_facts(records_dir, project_context, seed_ids=None, tags=None, limit=10):
    """Return same-project facts connected to seeds by non-project tags.

    With no seeds or tags, return the project's most recent facts. Shared tags
    describe metadata similarity and are not asserted semantic relationships.
    """
    if not project_context or project_context == 'global':
        raise ValueError('A specific project_context is required')
    if not 1 <= limit <= 50:
        raise ValueError('limit must be between 1 and 50')
    seeds = set(seed_ids or [])
    selected_tags = set(tags or [])
    records = {}
    by_tag = defaultdict(set)
    warnings = []
    for path in Path(records_dir).glob('*.json'):
        try:
            record = json.loads(path.read_text(encoding='utf-8'))
            if record.get('project_context') != project_context:
                continue
            record_id = record['id']
            records[record_id] = record
            for tag in record.get('tags', []):
                if isinstance(tag, str) and not tag.startswith('project:') and tag != 'iteration':
                    by_tag[tag].add(record_id)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            warnings.append(f'{path.name}: {exc}')
    missing = sorted(seeds - records.keys())
    if missing:
        raise ValueError('seed IDs not found in the requested project: ' + ', '.join(missing))
    for seed in seeds:
        selected_tags.update(tag for tag in records[seed].get('tags', []) if tag in by_tag)
    candidates = set().union(*(by_tag[tag] for tag in selected_tags if tag in by_tag)) if selected_tags else (set(records) if not seeds and not tags else set())
    candidates.update(seeds)
    def ranking(record_id):
        record = records[record_id]
        overlap = len(selected_tags.intersection(record.get('tags', [])))
        return (record_id in seeds, overlap, record.get('created_at', ''), record_id)
    ordered = sorted(candidates, key=ranking, reverse=True)
    facts = []
    for record_id in ordered[:limit]:
        record = records[record_id]
        facts.append({key: record.get(key) for key in ('id', 'fact', 'tags', 'project_context', 'source_file', 'created_at')})
    return {'project_context': project_context, 'facts': facts,
            'edges': [{'fact_id': item['id'], 'tag': tag} for item in facts
                      for tag in item.get('tags') or [] if tag in selected_tags],
            'truncated': len(ordered) > limit, 'warnings': warnings}
