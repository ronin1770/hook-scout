from pathlib import Path
from typing import Any

from hook_scout.exceptions import MissingDependencyError
from hook_scout.models import Segment


class FasterWhisperTranscriber:
    def __init__(self, model: str = "small", device: str = "cpu", compute_type: str = "int8"):
        self.model_name = model
        self.device = device
        self.compute_type = compute_type
        self._model: Any = None

    def transcribe(self, audio: Path) -> tuple[list[Segment], float | None]:
        if self._model is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:
                raise MissingDependencyError(
                    "Install hook-scout[transcribe] for faster-whisper"
                ) from exc
            self._model = WhisperModel(
                self.model_name, device=self.device, compute_type=self.compute_type
            )
        segments, info = self._model.transcribe(str(audio), vad_filter=True)
        return [
            Segment(float(s.start), float(s.end), s.text.strip())
            for s in segments
            if s.text.strip()
        ], float(info.duration)
