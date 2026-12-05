import sys
from pathlib import Path

from pywails.config import AppConfig
from pywails.platforms.base import Platform, run_tool
from pywails.platforms.winres import set_window_icon


class Windows(Platform):
    name = "windows"
    exe_suffix = ".exe"
    icon_suffix = ".ico"

    def brand(self, executable: Path, config: AppConfig) -> None:
        run_tool(
            [
                "rcedit",
                str(executable),
                "--set-version-string", "ProductName", config.display_title,
                "--set-version-string", "FileDescription", config.display_title,
                "--set-file-version", config.version,
                "--set-product-version", config.version,
            ]
        )
        if config.icon:
            self._set_icon(executable, config.icon)

    @staticmethod
    def _set_icon(executable: Path, icon: Path) -> None:
        if sys.platform == "win32":
            set_window_icon(executable, icon)
        else:
            run_tool(["rcedit", str(executable), "--set-icon", str(icon)])
