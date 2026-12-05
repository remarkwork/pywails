import subprocess
from pathlib import Path

from pywails.config import AppConfig
from pywails.errors import ExportError


def run_tool(command: list[str]) -> None:
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise ExportError(f"{command[0]} was not found on PATH") from exc
    except subprocess.CalledProcessError as exc:
        raise ExportError(f"{command[0]} failed: {exc.stderr.strip()}") from exc


class Platform:
    name = ""
    exe_suffix = ""
    icon_suffix = ""
    stub = "engine"
    companions: tuple[str, ...] = ()

    def brand(self, executable: Path, config: AppConfig) -> None:
        return None

    def finish_folder(self, root: Path, config: AppConfig) -> Path:
        return root
