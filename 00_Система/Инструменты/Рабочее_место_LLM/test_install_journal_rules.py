import tempfile
import unittest
from pathlib import Path
from install_journal_rules import plan, FILES, COPY, BEGIN

SOURCE = '---\nname: project-iteration-log\n---\n# Contract\n[Memory](../memorydb/SKILL.md)\n'

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
    def tearDown(self):
        self.tmp.cleanup()
    def apply(self, changes):
        for path, (_, new) in changes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(new)
    def test_all_and_idempotence(self):
        original = b'\xef\xbb\xbf# Existing\r\nKeep this.\r\n'
        (self.root / 'AGENTS.md').write_bytes(original)
        changes = plan(self.root, SOURCE, FILES.values(), 'docs/iteration-log.md')
        self.assertEqual(len(changes), 5)
        self.assertFalse((self.root / COPY).exists())
        self.apply(changes)
        self.assertTrue((self.root / 'AGENTS.md').read_bytes().startswith(original))
        self.assertIn(b'alwaysApply: true', (self.root / FILES['cursor']).read_bytes())
        self.assertIn(b'github.com/Oburec1985/AGrav/blob/main/', (self.root / COPY).read_bytes())
        self.assertFalse(plan(self.root, SOURCE, FILES.values(), 'docs/iteration-log.md'))
        changes = plan(self.root, SOURCE + '\nNew requirement.\n', FILES.values(), 'docs/iteration-log.md')
        self.assertEqual(list(changes), [self.root / COPY])
    def test_refuse_unmanaged_copy(self):
        path = self.root / COPY
        path.parent.mkdir(parents=True)
        path.write_text('manual', encoding='utf-8')
        with self.assertRaises(ValueError):
            plan(self.root, SOURCE, ['AGENTS.md'])
    def test_refuse_malformed_and_escape(self):
        (self.root / 'AGENTS.md').write_text(BEGIN, encoding='utf-8')
        for name in ['AGENTS.md', '../outside.md', '/tmp/outside.md']:
            with self.assertRaises(ValueError):
                plan(self.root, SOURCE, [name])
    def test_cursor_nonmandatory_rule_refused(self):
        p = self.root / FILES['cursor']
        p.parent.mkdir(parents=True)
        p.write_text('---\nalwaysApply: false\n---\n', encoding='utf-8')
        with self.assertRaises(ValueError):
            plan(self.root, SOURCE, [FILES['cursor']])
    def test_custom_rule(self):
        changes = plan(self.root, SOURCE, ['custom/rules.md'])
        self.apply(changes)
        self.assertTrue((self.root / 'custom/rules.md').exists())
        self.assertFalse((self.root / 'AGENTS.md').exists())

if __name__ == '__main__':
    unittest.main()
