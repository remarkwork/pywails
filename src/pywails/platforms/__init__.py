from pywails.errors import ConfigError
from pywails.platforms.base import Platform
from pywails.platforms.darwin import Darwin
from pywails.platforms.linux import Linux
from pywails.platforms.windows import Windows

PLATFORMS = {platform.name: platform for platform in (Linux(), Windows(), Darwin())}


def get(name: str) -> Platform:
    try:
        return PLATFORMS[name]
    except KeyError as exc:
        raise ConfigError(f"unsupported platform: {name}") from exc
