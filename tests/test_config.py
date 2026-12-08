import json
import unittest

from pywails import AppConfig, ConfigError, Storage
from tests.support import ExportTestCase


class AppConfigTests(ExportTestCase):
    def test_rejects_bad_name(self):
        with self.assertRaises(ConfigError):
            AppConfig(name="bad name", source=self.source)

    def test_rejects_bad_version(self):
        with self.assertRaises(ConfigError):
            AppConfig(name="demo", source=self.source, version="one")

    def test_rejects_missing_source(self):
        with self.assertRaises(ConfigError):
            AppConfig(name="demo", source=self.root / "missing")

    def test_requires_index_html(self):
        (self.source / "index.html").unlink()
        with self.assertRaises(ConfigError):
            AppConfig(name="demo", source=self.source)

    def test_rejects_non_positive_size(self):
        with self.assertRaises(ConfigError):
            AppConfig(name="demo", source=self.source, width=0)

    def test_rejects_missing_icon(self):
        with self.assertRaises(ConfigError):
            AppConfig(name="demo", source=self.source, icon=self.root / "icon.png")

    def test_accepts_string_paths(self):
        config = AppConfig(name="demo", source=str(self.source))
        self.assertEqual(config.source, self.source)

    def test_manifest_defaults_title_to_name(self):
        manifest = json.loads(AppConfig(name="demo", source=self.source).manifest())
        self.assertEqual(manifest["title"], "demo")
        self.assertEqual(manifest["icon"], "")
        self.assertTrue(manifest["resizable"])

    def test_manifest_carries_window_options(self):
        icon = self.root / "icon.png"
        icon.write_bytes(b"png")
        config = AppConfig(
            name="demo", source=self.source, title="Demo", icon=icon, width=800, height=600, frameless=True
        )
        manifest = json.loads(config.manifest())
        self.assertEqual((manifest["width"], manifest["height"]), (800, 600))
        self.assertEqual(manifest["icon"], "icon.png")
        self.assertTrue(manifest["frameless"])

    def test_bundle_id_uses_identifier_when_given(self):
        config = AppConfig(name="demo", source=self.source, identifier="org.example.demo")
        self.assertEqual(config.bundle_id, "org.example.demo")
        self.assertEqual(AppConfig(name="demo", source=self.source).bundle_id, "com.pywails.demo")

    def test_manifest_storage_defaults_to_appdata_named_after_app(self):
        manifest = json.loads(AppConfig(name="demo", source=self.source).manifest())
        self.assertEqual(manifest["storage"], {"location": "appdata", "directory": "demo"})

    def test_manifest_storage_executable_root(self):
        config = AppConfig(name="demo", source=self.source, storage=Storage("executable"))
        self.assertEqual(json.loads(config.manifest())["storage"], {"location": "executable", "directory": ""})

    def test_manifest_storage_custom_directory(self):
        config = AppConfig(name="demo", source=self.source, storage=Storage("appdata", "my/data"))
        self.assertEqual(json.loads(config.manifest())["storage"]["directory"], "my/data")

    def test_storage_rejects_unknown_location(self):
        with self.assertRaises(ConfigError):
            Storage("desktop")

    def test_storage_rejects_escaping_directories(self):
        for directory in ("..", "a/../../b", "/etc", "C:\\data", "\\\\server\\share"):
            with self.subTest(directory=directory), self.assertRaises(ConfigError):
                Storage("appdata", directory)

    def test_source_may_not_contain_helper_script(self):
        (self.source / "pywails.js").write_text("")
        with self.assertRaises(ConfigError):
            AppConfig(name="demo", source=self.source)


if __name__ == "__main__":
    unittest.main()
