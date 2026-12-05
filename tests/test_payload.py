import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from pywails.payload import Entry, attach, build_archive, read_archive


class PayloadTests(unittest.TestCase):
    def archive(self):
        return build_archive([Entry("a.txt", b"alpha"), Entry("bin/run", b"#!run", True)])

    def test_archive_round_trip(self):
        with zipfile.ZipFile(io.BytesIO(self.archive())) as zipped:
            self.assertEqual(zipped.read("a.txt"), b"alpha")
            self.assertEqual(zipped.namelist(), ["a.txt", "bin/run"])

    def test_executable_bit_is_recorded(self):
        with zipfile.ZipFile(io.BytesIO(self.archive())) as zipped:
            modes = {info.filename: info.external_attr >> 16 for info in zipped.infolist()}
        self.assertEqual(modes, {"a.txt": 0o644, "bin/run": 0o755})

    def test_archive_is_reproducible(self):
        self.assertEqual(self.archive(), self.archive())

    def test_attach_appends_archive_and_trailer(self):
        with tempfile.TemporaryDirectory() as workdir:
            stub = Path(workdir) / "stub"
            stub.write_bytes(b"stub-binary-content")
            destination = Path(workdir) / "app"
            attach(stub, self.archive(), destination)
            self.assertTrue(destination.read_bytes().startswith(b"stub-binary-content"))
            self.assertEqual(read_archive(destination), self.archive())

    def test_read_archive_ignores_plain_binaries(self):
        with tempfile.TemporaryDirectory() as workdir:
            plain = Path(workdir) / "plain"
            plain.write_bytes(b"x" * 64)
            self.assertIsNone(read_archive(plain))


if __name__ == "__main__":
    unittest.main()
