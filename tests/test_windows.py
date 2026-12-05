import struct
import unittest
from pathlib import Path
from unittest import mock

from pywails import AppConfig, ExportError
from pywails.platforms.windows import Windows
from pywails.platforms.winres import APP_ICON_ID, GROUP_ENTRY, HEADER, ICO_ENTRY, icon_resources
from tests.support import ExportTestCase


def make_ico(images):
    offset = HEADER.size + ICO_ENTRY.size * len(images)
    table, body = b"", b""
    for size, data in images:
        table += ICO_ENTRY.pack(size, size, 0, 0, 1, 32, len(data), offset + len(body))
        body += data
    return HEADER.pack(0, 1, len(images)) + table + body


class IconResourceTests(unittest.TestCase):
    def test_group_lists_every_image_with_sequential_ids(self):
        group, images = icon_resources(make_ico([(16, b"small"), (32, b"bigger-image")]))
        self.assertEqual(images, [(1, b"small"), (2, b"bigger-image")])
        self.assertEqual(len(group), HEADER.size + 2 * GROUP_ENTRY.size)
        self.assertEqual(HEADER.unpack_from(group), (0, 1, 2))
        ids = [fields[-1] for fields in GROUP_ENTRY.iter_unpack(group[HEADER.size :])]
        self.assertEqual(ids, [1, 2])

    def test_group_entry_keeps_sizes(self):
        group, _ = icon_resources(make_ico([(48, b"x" * 10)]))
        width, height, _, _, _, bits, size, _ = GROUP_ENTRY.unpack_from(group, HEADER.size)
        self.assertEqual((width, height, bits, size), (48, 48, 32, 10))

    def test_rejects_cursor_files(self):
        with self.assertRaises(ExportError):
            icon_resources(struct.pack("<HHH", 0, 2, 0))

    def test_wails_looks_for_icon_group_three(self):
        self.assertEqual(APP_ICON_ID, 3)


class WindowsBrandTests(ExportTestCase):
    def config(self):
        icon = self.root / "icon.ico"
        icon.write_bytes(make_ico([(16, b"small")]))
        return AppConfig(name="demo", source=self.source, icon=icon)

    def test_native_writer_sets_icon_on_windows(self):
        config = self.config()
        with mock.patch("pywails.platforms.windows.sys.platform", "win32"), mock.patch(
            "pywails.platforms.windows.set_window_icon"
        ) as set_icon, mock.patch("pywails.platforms.windows.run_tool") as run_tool:
            Windows().brand(Path("demo.exe"), config)
        set_icon.assert_called_once_with(Path("demo.exe"), config.icon)
        self.assertNotIn("--set-icon", run_tool.call_args.args[0])

    def test_rcedit_sets_icon_elsewhere(self):
        config = self.config()
        with mock.patch("pywails.platforms.windows.sys.platform", "linux"), mock.patch(
            "pywails.platforms.windows.set_window_icon"
        ) as set_icon, mock.patch("pywails.platforms.windows.run_tool") as run_tool:
            Windows().brand(Path("demo.exe"), config)
        set_icon.assert_not_called()
        self.assertIn("--set-icon", run_tool.call_args.args[0])

    def test_no_icon_means_only_version_strings(self):
        config = AppConfig(name="demo", source=self.source)
        with mock.patch("pywails.platforms.windows.set_window_icon") as set_icon, mock.patch(
            "pywails.platforms.windows.run_tool"
        ) as run_tool:
            Windows().brand(Path("demo.exe"), config)
        set_icon.assert_not_called()
        run_tool.assert_called_once()


if __name__ == "__main__":
    unittest.main()
