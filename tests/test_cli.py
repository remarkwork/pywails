import argparse
import contextlib
import io
import json
import unittest
from pathlib import Path

from pywails import Target
from pywails.cli import main, parse_size
from tests.support import ExportTestCase


class ParseSizeTests(unittest.TestCase):
    def test_parses_width_and_height(self):
        self.assertEqual(parse_size("800x600"), (800, 600))

    def test_rejects_malformed_values(self):
        for value in ("800", "x600", "axb", "800x"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                parse_size(value)


class CliTests(ExportTestCase):
    def run_cli(self, *arguments):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(["export", str(self.source), "--output", str(self.output), *arguments])
        return code, stdout.getvalue(), stderr.getvalue()

    def exported_manifest(self, stdout):
        artifact = Path(stdout.strip())
        return json.loads(next(artifact.rglob("app.json")).read_text())

    def test_export_prints_artifact_and_writes_options(self):
        self.install_engines(Target.host())
        code, stdout, _ = self.run_cli("--name", "demo", "--size", "800x600", "--frameless", "--no-resizable")
        manifest = self.exported_manifest(stdout)
        self.assertEqual(code, 0)
        self.assertEqual((manifest["width"], manifest["height"]), (800, 600))
        self.assertTrue(manifest["frameless"])
        self.assertFalse(manifest["resizable"])

    def test_storage_options(self):
        self.install_engines(Target.host())
        _, stdout, _ = self.run_cli("--name", "demo", "--storage-location", "executable", "--storage-dir", "data")
        self.assertEqual(self.exported_manifest(stdout)["storage"], {"location": "executable", "directory": "data"})

    def test_file_layout(self):
        self.install_engines(Target.host())
        code, stdout, _ = self.run_cli("--name", "demo", "--layout", "file")
        self.assertEqual(code, 0)
        self.assertTrue(Path(stdout.strip()).is_file())

    def test_errors_return_status_one(self):
        code, _, stderr = self.run_cli("--name", "demo")
        self.assertEqual(code, 1)
        self.assertTrue(stderr.startswith("pywails:"))

    def test_invalid_name_is_reported(self):
        code, _, stderr = self.run_cli("--name", "bad name")
        self.assertEqual(code, 1)
        self.assertIn("name", stderr)


if __name__ == "__main__":
    unittest.main()
