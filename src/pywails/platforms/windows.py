from pathlib import Path

from pywails.config import AppConfig
from pywails.platforms.base import Platform, run_tool


class Windows(Platform):
    name = "windows"
    exe_suffix = ".exe"
    icon_suffix = ".ico"

    def brand(self, executable: Path, config: AppConfig) -> None:
        command = [
            "rcedit",
            str(executable),
            "--set-version-string", "ProductName", config.display_title,
            "--set-version-string", "FileDescription", config.display_title,
            "--set-file-version", config.version,
            "--set-product-version", config.version,
        ]
        if config.icon:
            command += ["--set-icon", str(config.icon)]
        run_tool(command)
