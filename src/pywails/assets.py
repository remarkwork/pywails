from pathlib import Path

HELPER_NAME = "pywails.js"


def helper_script() -> bytes:
    return (Path(__file__).parent / "assets" / HELPER_NAME).read_bytes()
