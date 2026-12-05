import sys
from dataclasses import dataclass
from platform import machine

from pywails import platforms
from pywails.errors import ConfigError

OS_NAMES = {"linux": "linux", "win32": "windows", "darwin": "darwin"}
ARCH_NAMES = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}


@dataclass(frozen=True)
class Target:
    os: str
    arch: str

    @classmethod
    def host(cls) -> "Target":
        try:
            return cls(OS_NAMES[sys.platform], ARCH_NAMES[machine().lower()])
        except KeyError as exc:
            raise ConfigError(f"unsupported host: {sys.platform} {machine()}") from exc

    @property
    def key(self) -> str:
        return f"{self.os}-{self.arch}"

    @property
    def platform(self) -> platforms.Platform:
        return platforms.get(self.os)
