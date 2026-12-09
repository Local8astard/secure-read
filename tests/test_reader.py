"""Independent synthetic checks; no sample material from existing readers."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'bounded_reader.py'
FIXTURE_MARKER = 'SR_SYNTHETIC_TEST_MARKER'


class ReaderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, path, mode='read', code=0):
        p = subprocess.run([sys.executable, '-IB', str(SCRIPT), mode, str(path)],
                           capture_output=True, timeout=4)
        self.assertEqual(p.returncode, code)
        self.assertEqual(p.stderr, b'')
        self.assertNotIn(FIXTURE_MARKER.encode(), p.stdout)
        return json.loads(p.stdout)

    def test_plain(self):
        p = self.root / (FIXTURE_MARKER + '.txt')
        p.write_text(FIXTURE_MARKER + ' - quiet\n')
        self.assertEqual(self.cli(p), {'status': 'inspected', 'view': 'text', 'observations': {}})

    def test_selected_html(self):
        p = self.root / (FIXTURE_MARKER + '.html')
        data = f'<p>{FIXTURE_MARKER}</p>\n<!--{FIXTURE_MARKER}--><template>{FIXTURE_MARKER}</template>\n<section hidden title="{FIXTURE_MARKER}"></section>\n\u2066\u2069'
        p.write_text(data)
        self.assertEqual(self.cli(p)['observations'], {
            'comment': {'count': 1, 'first_line': 2}, 'template': {'count': 1, 'first_line': 2},
            'hidden': {'count': 1, 'first_line': 3}, 'title': {'count': 1, 'first_line': 3},
            'format_control': {'count': 2, 'first_line': 4}})
        self.assertEqual(p.read_text(), data)

    def test_plain_format_control(self):
        p = self.root / 'note.txt'
        p.write_text(f'<!--{FIXTURE_MARKER}-->\n\u200b')
        self.assertEqual(self.cli(p)['observations'], {'format_control': {'first_line': 2, 'count': 1}})

    def test_rejections(self):
        for name, data in [('z.bin', b'abc'), ('z.txt', b'\x00'), ('z.txt', b'\xff'), ('z.txt', b'a'*32769)]:
            p = self.root / name
            p.write_bytes(data)
            self.assertEqual(self.cli(p, code=2), {'status': 'unassessed'})
        p.write_text('note')
        leaf = self.root / 'link.txt'
        leaf.symlink_to(p)
        parent = self.root / 'alias'
        parent.symlink_to(self.root)
        fifo = self.root / 'pipe.txt'
        os.mkfifo(fifo)
        for bad in (leaf, parent / 'z.txt', fifo, self.root / 'missing.txt', 'relative.txt', str(self.root)+'/../z.txt'):
            self.assertEqual(self.cli(bad, code=2), {'status': 'unassessed'})
        if os.geteuid() != 0:
            p.chmod(0)
            self.assertEqual(self.cli(p, code=2), {'status': 'unassessed'})

    def test_inventory(self):
        (self.root / 'hooks').mkdir()
        (self.root / 'hooks' / FIXTURE_MARKER).write_text(FIXTURE_MARKER)
        os.mkfifo(self.root / 'package.json')
        (self.root / 'SKILL.md').symlink_to(self.root / FIXTURE_MARKER)
        self.assertEqual(self.cli(self.root, 'inventory'), {
            'status': 'inventoried', 'slots': {'hook_directory': 'directory',
            'package_descriptor': 'other', 'skill_descriptor': 'symlink'}})
        (self.root / 'package.json').unlink()
        self.assertEqual(self.cli(self.root, 'inventory')['slots']['package_descriptor'], 'absent')

    def test_exact_limit_and_plain_html(self):
        p = self.root / (FIXTURE_MARKER + '.htm')
        p.write_bytes(b'<p>ordinary</p>'.ljust(32768, b' '))
        self.assertEqual(self.cli(p), {'status': 'inspected', 'view': 'html', 'observations': {}})

    def test_metadata_categories(self):
        p = self.root / 'sheet.html'
        p.write_text(f'<script>{FIXTURE_MARKER}</script><style>{FIXTURE_MARKER}</style>'
                     f'<img alt="{FIXTURE_MARKER}" aria-label="{FIXTURE_MARKER}" aria-hidden="true">')
        self.assertEqual(self.cli(p)['observations'], {k: {'count': 1, 'first_line': 1}
                         for k in ('script', 'style', 'alt', 'aria-label', 'aria-hidden')})

    def test_changed_during_read(self):
        p = self.root / 'swap.txt'
        p.write_text(FIXTURE_MARKER)
        spec = importlib.util.spec_from_file_location('observer', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        actual_read = os.read
        def swap(fd, size):
            data = actual_read(fd, size)
            if data:
                p.rename(self.root / 'original')
                p.write_text(FIXTURE_MARKER)
            return data
        with patch.object(module.os, 'read', swap), self.assertRaises(module.Refused):
            module.inspect(str(p))


if __name__ == '__main__':
    unittest.main()
