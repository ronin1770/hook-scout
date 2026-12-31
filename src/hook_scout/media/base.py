from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from hook_scout.models import AcquisitionStatus


@dataclass(frozen=True, slots=True)
class Acquisition:
    status: AcquisitionStatus
    path: Path | None = None
    error: str | None = None
    temporary: bool = False


class MediaResolver(Protocol):
    def supports(self, url: str) -> bool: ...
    def acquire(self, url: str, destination: Path) -> Acquisition: ...
