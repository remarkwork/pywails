from dataclasses import dataclass, field
from pathlib import Path

from pywails.target import Target


@dataclass(kw_only=True)
class ExportOptions:
    output: Path = Path("dist")
    layout: str = "folder"
    target: Target = field(default_factory=Target.host)
    brand: bool = True

    def __post_init__(self):
        self.output = Path(self.output)
