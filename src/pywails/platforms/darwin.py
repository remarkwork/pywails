import plistlib
import shutil
from pathlib import Path

from pywails.config import AppConfig
from pywails.platforms.base import Platform


class Darwin(Platform):
    name = "darwin"
    icon_suffix = ".icns"

    def finish_folder(self, root: Path, config: AppConfig) -> Path:
        bundle = root.parent / f"{config.name}.app"
        shutil.rmtree(bundle, ignore_errors=True)
        macos = bundle / "Contents" / "MacOS"
        macos.mkdir(parents=True)
        shutil.move(root / config.name, macos / config.name)
        shutil.move(root, bundle / "Contents" / "Resources")
        info = {
            "CFBundleName": config.name,
            "CFBundleDisplayName": config.display_title,
            "CFBundleIdentifier": config.bundle_id,
            "CFBundleExecutable": config.name,
            "CFBundleVersion": config.version,
            "CFBundleShortVersionString": config.version,
            "CFBundlePackageType": "APPL",
            "NSHighResolutionCapable": True,
        }
        if config.icon:
            info["CFBundleIconFile"] = config.icon_entry
        (bundle / "Contents" / "Info.plist").write_bytes(plistlib.dumps(info))
        return bundle
