import io
import json
import plistlib
import unittest
import zipfile
from unittest import mock

from pywails import (
    AppConfig,
    ConfigError,
    EngineNotFoundError,
    ExportOptions,
    Target,
    export,
)
from pywails.payload import read_archive
from tests.support import ExportTestCase

LINUX = Target("linux", "amd64")
WINDOWS = Target("windows", "amd64")
DARWIN = Target("darwin", "arm64")
WEB_FILES = {"app.json", "web/index.html", "web/assets/app.js", "web/pywails.js"}


def file_names(root):
    return {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}


class ExporterTestCase(ExportTestCase):
    def export_app(self, target, layout="folder", **config):
        self.install_engines(target)
        options = ExportOptions(output=self.output, layout=layout, target=target)
        return export(AppConfig(name="demo", source=self.source, **config), options)

    def archive(self, path):
        return zipfile.ZipFile(io.BytesIO(read_archive(path)))


class FolderLayoutTests(ExporterTestCase):
    def test_linux_folder_has_launcher_engine_and_assets(self):
        artifact = self.export_app(LINUX)
        self.assertEqual(artifact, self.output / "demo")
        self.assertEqual(file_names(artifact), WEB_FILES | {"demo", "engine"})
        self.assertEqual((artifact / "demo").read_bytes(), self.binary_bytes(LINUX, "launcher"))
        self.assertEqual((artifact / "engine").read_bytes(), self.binary_bytes(LINUX, "engine"))

    def test_windows_folder_is_branded(self):
        with mock.patch("pywails.platforms.windows.run_tool") as run_tool:
            artifact = self.export_app(WINDOWS, version="1.2.3")
        self.assertEqual(file_names(artifact), WEB_FILES | {"demo.exe"})
        command = run_tool.call_args.args[0]
        self.assertEqual(command[0], "rcedit")
        self.assertIn("1.2.3", command)

    def test_windows_branding_can_be_skipped(self):
        self.install_engines(WINDOWS)
        options = ExportOptions(output=self.output, target=WINDOWS, brand=False)
        with mock.patch("pywails.platforms.windows.run_tool") as run_tool:
            export(AppConfig(name="demo", source=self.source), options)
        run_tool.assert_not_called()

    def test_darwin_folder_becomes_app_bundle(self):
        artifact = self.export_app(DARWIN, identifier="org.example.demo")
        self.assertEqual(artifact, self.output / "demo.app")
        self.assertEqual(
            file_names(artifact),
            {
                "Contents/MacOS/demo",
                "Contents/Info.plist",
                "Contents/Resources/app.json",
                "Contents/Resources/web/index.html",
                "Contents/Resources/web/assets/app.js",
                "Contents/Resources/web/pywails.js",
            },
        )
        info = plistlib.loads((artifact / "Contents" / "Info.plist").read_bytes())
        self.assertEqual(info["CFBundleIdentifier"], "org.example.demo")
        self.assertEqual(info["CFBundleExecutable"], "demo")

    def test_icon_is_copied_with_platform_suffix(self):
        icon = self.root / "logo.png"
        icon.write_bytes(b"png")
        artifact = self.export_app(LINUX, icon=icon)
        self.assertEqual((artifact / "icon.png").read_bytes(), b"png")
        self.assertEqual(json.loads((artifact / "app.json").read_text())["icon"], "icon.png")

    def test_reexport_replaces_previous_output(self):
        artifact = self.export_app(LINUX)
        (artifact / "stale.txt").write_text("old")
        self.export_app(LINUX)
        self.assertNotIn("stale.txt", file_names(artifact))


class SingleFileLayoutTests(ExporterTestCase):
    def test_linux_single_file_embeds_engine_and_assets(self):
        artifact = self.export_app(LINUX, layout="file")
        self.assertEqual(artifact, self.output / "demo")
        self.assertTrue(artifact.read_bytes().startswith(self.binary_bytes(LINUX, "launcher")))
        with self.archive(artifact) as zipped:
            self.assertEqual(set(zipped.namelist()), WEB_FILES | {"engine"})
            self.assertEqual(json.loads(zipped.read("app.json"))["name"], "demo")

    def test_windows_single_file_has_no_companions(self):
        with mock.patch("pywails.platforms.windows.run_tool"):
            artifact = self.export_app(WINDOWS, layout="file")
        self.assertEqual(artifact, self.output / "demo.exe")
        with self.archive(artifact) as zipped:
            self.assertEqual(set(zipped.namelist()), WEB_FILES)

    def test_brand_runs_before_payload_is_attached(self):
        seen = []
        with mock.patch("pywails.platforms.windows.run_tool", side_effect=lambda command: seen.append(command)):
            artifact = self.export_app(WINDOWS, layout="file")
        self.assertNotEqual(seen[0][1], str(artifact))
        self.assertIsNotNone(read_archive(artifact))


class ValidationTests(ExporterTestCase):
    def test_missing_engine_binaries(self):
        with self.assertRaises(EngineNotFoundError):
            export(
                AppConfig(name="demo", source=self.source),
                ExportOptions(output=self.output, target=LINUX),
            )

    def test_unknown_layout(self):
        with self.assertRaises(ConfigError):
            self.export_app(LINUX, layout="zip")

    def test_icon_suffix_must_match_platform(self):
        icon = self.root / "logo.png"
        icon.write_bytes(b"png")
        with self.assertRaises(ConfigError):
            self.export_app(WINDOWS, icon=icon)


if __name__ == "__main__":
    unittest.main()
