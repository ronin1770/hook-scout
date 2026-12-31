from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class AcquisitionStatus(StrEnum):
    NOT_ATTEMPTED = "not_attempted"
    ACQUIRED = "acquired"
    UNAVAILABLE = "unavailable"
    UNSUPPORTED = "unsupported_source"
    FAILED = "acquisition_failed"


class ExtractionStatus(StrEnum):
    SUCCESS = "transcribed"
    NO_SPEECH = "no_speech_detected"
    ACQUISITION_FAILED = "acquisition_failed"
    FFMPEG_MISSING = "ffmpeg_missing"
    AUDIO_FAILED = "audio_extraction_failed"
    STT_FAILED = "transcription_failed"
    DUPLICATE = "duplicate_source_id"


@dataclass(frozen=True, slots=True)
class SourceItem:
    source: str
    source_id: str | None = None
    creator: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    source_filename: str | None = None
    research_source_file: str | None = None
    snapshot_utc: str | None = None


@dataclass(frozen=True, slots=True)
class Segment:
    start: float
    end: float
    text: str


@dataclass(slots=True)
class ExtractionResult:
    source: SourceItem
    status: ExtractionStatus
    acquisition_status: AcquisitionStatus = AcquisitionStatus.NOT_ATTEMPTED
    transcript: str = ""
    segments: list[Segment] = field(default_factory=list)
    requested_window_seconds: float = 15.0
    actual_window_seconds: float | None = None
    transcription_settings: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    media_path: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
