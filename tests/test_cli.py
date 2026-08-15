import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from linecount.cli import main


class CliTest(unittest.TestCase):
    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.py').write_text('# comment\nvalue = 1\n\n', encoding='utf-8')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(root), '--ext', 'py', '--json'])
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload['total']['code'], 1)
        self.assertEqual(payload['total']['comment'], 1)
        self.assertEqual(payload['total']['blank'], 1)

    def test_table_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.py').write_text("print('ok')\n", encoding='utf-8')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(root), '--ext', 'py'])
        self.assertEqual(code, 0)
        self.assertIn('path', out.getvalue())
        self.assertIn('a.py', out.getvalue())
        self.assertIn('TOTAL', out.getvalue())

    def test_no_matches_returns_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            with redirect_stderr(err):
                code = main([tmp, '--ext', 'py'])
        self.assertEqual(code, 1)
        self.assertIn('no matching files', err.getvalue())

    def test_unknown_extension_exits(self):
        with self.assertRaises(SystemExit) as raised:
            main(['missing', '--ext', 'txt'])
        self.assertEqual(raised.exception.code, 2)
