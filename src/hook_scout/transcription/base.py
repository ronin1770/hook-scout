from pathlib import Path
from typing import Protocol

from hook_scout.models import Segment


class Transcriber(Protocol):
    def transcribe(self, audio: Path) -> tuple[list[Segment], float | None]: ...
