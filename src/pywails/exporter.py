from pathlib import Path

from pywails.config import AppConfig
from pywails.errors import ConfigError
from pywails.layouts import LAYOUTS
from pywails.options import ExportOptions


def validate(config: AppConfig, options: ExportOptions) -> None:
    platform = options.target.platform
    if options.layout not in LAYOUTS:
        raise ConfigError(f"layout must be one of: {', '.join(sorted(LAYOUTS))}")
    if config.icon and config.icon.suffix != platform.icon_suffix:
        raise ConfigError(f"{platform.name} icons must be {platform.icon_suffix} files")


def export(config: AppConfig, options: ExportOptions | None = None) -> Path:
    options = options or ExportOptions()
    validate(config, options)
    options.output.mkdir(parents=True, exist_ok=True)
    return LAYOUTS[options.layout].build(config, options)
