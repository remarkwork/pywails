import io
import shutil
import struct
import zipfile
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

MAGIC = b"PYWAILS1"
TRAILER = struct.Struct(">Q8s")
UNIX = 3
EPOCH = (1980, 1, 1, 0, 0, 0)


@dataclass(frozen=True)
class Entry:
    arcname: str
    data: bytes
    executable: bool = False


def build_archive(entries: Iterable[Entry]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry in entries:
            info = zipfile.ZipInfo(entry.arcname, EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = UNIX
            info.external_attr = (0o755 if entry.executable else 0o644) << 16
            archive.writestr(info, entry.data)
    return buffer.getvalue()


def attach(stub: Path, archive: bytes, destination: Path) -> None:
    shutil.copyfile(stub, destination)
    with destination.open("ab") as output:
        output.write(archive)
        output.write(TRAILER.pack(len(archive), MAGIC))
    destination.chmod(0o755)


def read_archive(path: Path) -> bytes | None:
    with path.open("rb") as source:
        source.seek(-TRAILER.size, io.SEEK_END)
        size, magic = TRAILER.unpack(source.read(TRAILER.size))
        if magic != MAGIC:
            return None
        source.seek(-TRAILER.size - size, io.SEEK_END)
        return source.read(size)
