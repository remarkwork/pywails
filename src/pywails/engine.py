import os
from pathlib import Path

from pywails.errors import EngineNotFoundError
from pywails.target import Target

ENGINE_DIR_ENV = "PYWAILS_ENGINE_DIR"


def bin_root() -> Path:
    override = os.environ.get(ENGINE_DIR_ENV)
    return Path(override) if override else Path(__file__).parent / "bin"


def binary(target: Target, name: str) -> Path:
    path = bin_root() / target.key / f"{name}{target.platform.exe_suffix}"
    if not path.is_file():
        raise EngineNotFoundError(f"{path.name} for {target.key} is not bundled in this pywails install")
    return path
