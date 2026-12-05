import json
import re
from dataclasses import dataclass
from pathlib import Path

from pywails.errors import ConfigError

NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
VERSION_PATTERN = re.compile(r"\d+(\.\d+){0,3}")


def require(condition: object, message: str) -> None:
    if not condition:
        raise ConfigError(message)


@dataclass(kw_only=True)
class AppConfig:
    name: str
    source: Path
    title: str = ""
    version: str = "0.1.0"
    identifier: str = ""
    icon: Path | None = None
    width: int = 1024
    height: int = 768
    min_width: int = 0
    min_height: int = 0
    resizable: bool = True
    frameless: bool = False
    always_on_top: bool = False
    fullscreen: bool = False

    def __post_init__(self):
        self.source = Path(self.source)
        if self.icon is not None:
            self.icon = Path(self.icon)
        require(NAME_PATTERN.fullmatch(self.name), "name may only use letters, digits, '-' and '_'")
        require(VERSION_PATTERN.fullmatch(self.version), "version must look like 1.2.3")
        require(self.source.is_dir(), f"source directory not found: {self.source}")
        require((self.source / "index.html").is_file(), "source must contain index.html")
        require(self.width > 0 and self.height > 0, "window size must be positive")
        require(self.min_width >= 0 and self.min_height >= 0, "minimum size cannot be negative")
        require(self.icon is None or self.icon.is_file(), f"icon not found: {self.icon}")

    @property
    def display_title(self) -> str:
        return self.title or self.name

    @property
    def bundle_id(self) -> str:
        return self.identifier or f"com.pywails.{self.name}"

    @property
    def icon_entry(self) -> str:
        return f"icon{self.icon.suffix}" if self.icon else ""

    def manifest(self) -> bytes:
        data = {
            "name": self.name,
            "title": self.display_title,
            "version": self.version,
            "icon": self.icon_entry,
            "width": self.width,
            "height": self.height,
            "min_width": self.min_width,
            "min_height": self.min_height,
            "resizable": self.resizable,
            "frameless": self.frameless,
            "always_on_top": self.always_on_top,
            "fullscreen": self.fullscreen,
        }
        return json.dumps(data, indent=2).encode()
