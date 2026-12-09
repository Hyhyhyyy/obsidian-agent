"""Local setup must never overwrite an existing personal overlay."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.setup.windows_materialize import copy_missing


class MaterializeTests(unittest.TestCase):
    def test_preserves_existing_overlay(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source, target = root / 'example', root / 'nested' / 'local'
            source.write_text('template', encoding='utf-8')
            copy_missing(source, target)
            self.assertEqual(target.read_text(encoding='utf-8'), 'template')
            target.write_text('local overlay', encoding='utf-8')
            copy_missing(source, target)
            self.assertEqual(target.read_text(encoding='utf-8'), 'local overlay')

    def test_missing_template_does_not_create_file(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            copy_missing(root / 'absent', root / 'local')
            self.assertFalse((root / 'local').exists())


if __name__ == '__main__':
    unittest.main()
