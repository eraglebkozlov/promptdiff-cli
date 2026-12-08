import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from promptdiff.cli import main


class CliTest(unittest.TestCase):
    def _write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = self._write(root, 'v1.md', '''You must cite sources.
''')
            new = self._write(root, 'v2.md', '''Cite sources.
''')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(['--json', str(old), str(new)])
            self.assertEqual(code, 0)
            payload = json.loads(out.getvalue())
            self.assertEqual(len(payload['removed_constraints']), 1)

    def test_fail_on_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = self._write(root, 'v1.md', '''Never mention pricing.
''')
            new = self._write(root, 'v2.md', '''Mention pricing.
''')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(['--fail-on-removed', str(old), str(new)])
            self.assertEqual(code, 1)

    def test_missing_file_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = root / 'missing.md'
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = main([str(missing), str(missing)])
            self.assertEqual(code, 2)
            self.assertIn('promptdiff:', err.getvalue())
