import shutil
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path

from pywails import engine
from pywails.assets import HELPER_NAME, helper_script
from pywails.config import AppConfig
from pywails.options import ExportOptions
from pywails.payload import Entry, attach, build_archive
from pywails.target import Target


def content(config: AppConfig) -> list[Entry]:
    files = sorted(path for path in config.source.rglob("*") if path.is_file())
    entries = [Entry(f"web/{path.relative_to(config.source).as_posix()}", path.read_bytes()) for path in files]
    entries.append(Entry(f"web/{HELPER_NAME}", helper_script()))
    entries.append(Entry("app.json", config.manifest()))
    if config.icon:
        entries.append(Entry(config.icon_entry, config.icon.read_bytes()))
    return entries


def companions(target: Target) -> list[Entry]:
    suffix = target.platform.exe_suffix
    return [
        Entry(f"{name}{suffix}", engine.binary(target, name).read_bytes(), True)
        for name in target.platform.companions
    ]


def place_stub(config: AppConfig, options: ExportOptions, destination: Path) -> None:
    target = options.target
    shutil.copyfile(engine.binary(target, target.platform.stub), destination)
    destination.chmod(0o755)
    if options.brand:
        target.platform.brand(destination, config)


def write_entry(root: Path, entry: Entry) -> None:
    path = root / entry.arcname
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(entry.data)
    if entry.executable:
        path.chmod(0o755)


class Layout(ABC):
    @abstractmethod
    def build(self, config: AppConfig, options: ExportOptions) -> Path: ...


class SingleFile(Layout):
    def build(self, config: AppConfig, options: ExportOptions) -> Path:
        target = options.target
        destination = options.output / f"{config.name}{target.platform.exe_suffix}"
        with tempfile.TemporaryDirectory() as workdir:
            stub = Path(workdir) / destination.name
            place_stub(config, options, stub)
            archive = build_archive([*content(config), *companions(target)])
            attach(stub, archive, destination)
        return destination


class AppFolder(Layout):
    def build(self, config: AppConfig, options: ExportOptions) -> Path:
        target = options.target
        root = options.output / config.name
        shutil.rmtree(root, ignore_errors=True)
        root.mkdir(parents=True)
        place_stub(config, options, root / f"{config.name}{target.platform.exe_suffix}")
        for entry in [*companions(target), *content(config)]:
            write_entry(root, entry)
        return target.platform.finish_folder(root, config)


LAYOUTS = {"file": SingleFile(), "folder": AppFolder()}
