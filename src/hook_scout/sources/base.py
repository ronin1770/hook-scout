from pathlib import Path
from typing import Protocol

from hook_scout.models import SourceItem


class SourceAdapter(Protocol):
    def load(self, path: str | Path) -> list[SourceItem]: ...
