import tempfile
import unittest
from pathlib import Path

from linecount.counter import (
    Counts,
    UnsupportedExtension,
    classify_line,
    count_file,
    count_paths,
    normalize_extensions,
)


class ClassifyLineTest(unittest.TestCase):
    def test_blank_line(self):
        self.assertEqual(classify_line('   \n', ('#',)), 'blank')

    def test_comment_line(self):
        self.assertEqual(classify_line('  # note\n', ('#',)), 'comment')

    def test_shebang_is_comment(self):
        self.assertEqual(classify_line('#!/usr/bin/env python\n', ('#',)), 'comment')

    def test_inline_comment_is_code(self):
        self.assertEqual(classify_line('value = 1  # note\n', ('#',)), 'code')

    def test_plain_code(self):
        self.assertEqual(classify_line("print('ok')\n", ('#',)), 'code')


class NormalizeExtensionsTest(unittest.TestCase):
    def test_adds_dot_and_deduplicates(self):
        self.assertEqual(normalize_extensions(['py, .sh', 'py']), ('.py', '.sh'))

    def test_rejects_unknown_extension(self):
        with self.assertRaises(UnsupportedExtension):
            normalize_extensions(['txt'])

    def test_rejects_empty_selection(self):
        with self.assertRaises(UnsupportedExtension):
            normalize_extensions([', '])


class CountFileTest(unittest.TestCase):
    def test_counts_mixed_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.py'
            path.write_text('# header\n\nvalue = 1  # inline\n', encoding='utf-8')
            counts = count_file(path)
        self.assertEqual(counts, Counts(code=1, comment=1, blank=1))
        self.assertEqual(counts.total, 3)

    def test_unsupported_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.txt'
            path.write_text('hello\n', encoding='utf-8')
            with self.assertRaises(UnsupportedExtension):
                count_file(path)


class CountPathsTest(unittest.TestCase):
    def test_filters_extensions_and_skips_vendor_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'src').mkdir()
            (root / 'src' / 'a.py').write_text("print('a')\n", encoding='utf-8')
            (root / 'src' / 'b.sh').write_text('# shell\n', encoding='utf-8')
            (root / 'node_modules').mkdir()
            (root / 'node_modules' / 'c.py').write_text("print('c')\n", encoding='utf-8')
            counts = count_paths([str(root)], ('.py',))
        self.assertEqual(len(counts), 1)
        self.assertEqual(counts[root / 'src' / 'a.py'].code, 1)
