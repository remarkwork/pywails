import ctypes
import struct
from ctypes import wintypes
from pathlib import Path

from pywails.errors import ExportError

RT_ICON = 3
RT_GROUP_ICON = 14
APP_ICON_ID = 3
NEUTRAL_LANGUAGE = 0
HEADER = struct.Struct("<HHH")
ICO_ENTRY = struct.Struct("<BBBBHHII")
GROUP_ENTRY = struct.Struct("<BBBBHHIH")
ICON_KIND = 1


def icon_resources(data: bytes) -> tuple[bytes, list[tuple[int, bytes]]]:
    _, kind, count = HEADER.unpack_from(data)
    if kind != ICON_KIND:
        raise ExportError("icon is not a valid .ico file")
    table = data[HEADER.size : HEADER.size + count * ICO_ENTRY.size]
    group = bytearray(HEADER.pack(0, ICON_KIND, count))
    images = []
    for number, fields in enumerate(ICO_ENTRY.iter_unpack(table), start=1):
        width, height, colors, _, planes, bits, size, offset = fields
        group += GROUP_ENTRY.pack(width, height, colors, 0, planes, bits, size, number)
        images.append((number, data[offset : offset + size]))
    return bytes(group), images


def update_resource(kernel32, handle, kind: int, name: int, data: bytes) -> bool:
    buffer = ctypes.create_string_buffer(data, len(data))
    return bool(kernel32.UpdateResourceW(handle, kind, name, NEUTRAL_LANGUAGE, buffer, len(data)))


def load_kernel32():
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
    kernel32.BeginUpdateResourceW.restype = wintypes.HANDLE
    kernel32.UpdateResourceW.argtypes = [
        wintypes.HANDLE,
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.WORD,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    kernel32.UpdateResourceW.restype = wintypes.BOOL
    kernel32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
    kernel32.EndUpdateResourceW.restype = wintypes.BOOL
    return kernel32


def set_window_icon(executable: Path, icon: Path) -> None:
    group, images = icon_resources(icon.read_bytes())
    kernel32 = load_kernel32()
    handle = kernel32.BeginUpdateResourceW(str(executable), False)
    if not handle:
        error = ctypes.WinError(ctypes.get_last_error())
        raise ExportError(f"cannot open {executable.name} for editing: {error}")
    resources = [(RT_ICON, number, data) for number, data in images]
    resources.append((RT_GROUP_ICON, APP_ICON_ID, group))
    written = all(update_resource(kernel32, handle, kind, name, data) for kind, name, data in resources)
    committed = kernel32.EndUpdateResourceW(handle, not written)
    if not (written and committed):
        raise ExportError(f"cannot write the icon into {executable.name}")
