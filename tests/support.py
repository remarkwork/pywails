import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pywails.engine import ENGINE_DIR_ENV

BINARY_NAMES = ("engine", "launcher")


class ExportTestCase(unittest.TestCase):
    def setUp(self):
        workdir = tempfile.TemporaryDirectory()
        self.addCleanup(workdir.cleanup)
        self.root = Path(workdir.name)
        self.engines = self.root / "engines"
        self.output = self.root / "dist"
        self.source = self.make_source()
        patcher = mock.patch.dict(os.environ, {ENGINE_DIR_ENV: str(self.engines)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def make_source(self):
        source = self.root / "web"
        (source / "assets").mkdir(parents=True)
        (source / "index.html").write_text("<h1>hi</h1>")
        (source / "assets" / "app.js").write_text("run()")
        return source

    def binary_bytes(self, target, name):
        return f"{target.key}-{name}".encode().ljust(64, b"\0")

    def install_engines(self, target):
        directory = self.engines / target.key
        directory.mkdir(parents=True, exist_ok=True)
        for name in BINARY_NAMES:
            path = directory / f"{name}{target.platform.exe_suffix}"
            path.write_bytes(self.binary_bytes(target, name))
