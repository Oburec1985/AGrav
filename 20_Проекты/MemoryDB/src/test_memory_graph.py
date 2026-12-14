import json
import tempfile
import unittest
from pathlib import Path
from src.memory_graph import related_facts


class GraphTests(unittest.TestCase):
    def test_project_scoped_neighborhood_and_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for record in [
                dict(id='a', fact='seed', project_context='p', tags=['topic', 'iteration'], created_at='2026-01-01'),
                dict(id='b', fact='related', project_context='p', tags=['topic'], created_at='2026-01-02'),
                dict(id='c', fact='other', project_context='p', tags=['other', 'iteration'], created_at='2026-01-03'),
                dict(id='d', fact='different project', project_context='q', tags=['topic'], created_at='2026-01-04'),
            ]:
                (root / (record['id'] + '.json')).write_text(json.dumps(record), encoding='utf-8')
            result = related_facts(root, 'p', seed_ids=['a'], limit=10)
            self.assertEqual({item['id'] for item in result['facts']}, {'a', 'b'})
            self.assertEqual(result['edges'], [{'fact_id': item['id'], 'tag': 'topic'} for item in result['facts']])
            self.assertTrue(related_facts(root, 'p', seed_ids=['a'], limit=1)['truncated'])
            self.assertEqual([x['id'] for x in related_facts(root, 'p', tags=['other'])['facts']], ['c'])
            with self.assertRaises(ValueError):
                related_facts(root, 'p', seed_ids=['d'])
            with self.assertRaises(ValueError):
                related_facts(root, 'global')

    def test_broken_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, 'bad.json').write_text('{', encoding='utf-8')
            self.assertEqual(len(related_facts(directory, 'p')['warnings']), 1)


if __name__ == '__main__':
    unittest.main()
