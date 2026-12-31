"""Library-first extraction workflow."""

import shutil
import tempfile
import wave
from pathlib import Path

from hook_scout.config import ExtractorConfig
from hook_scout.exceptions import MediaError, MissingDependencyError
from hook_scout.media.acquire import MediaAcquirer
from hook_scout.media.audio import AudioExtractor, FFmpegAudioExtractor
from hook_scout.media.base import MediaResolver
from hook_scout.models import AcquisitionStatus, ExtractionResult, ExtractionStatus, SourceItem
from hook_scout.output.exporter import export_result, result_stem
from hook_scout.sources.monid import MonidAdapter
from hook_scout.transcription.base import Transcriber
from hook_scout.transcription.faster_whisper import FasterWhisperTranscriber


class HookExtractor:
    """Extract opening speech; reuse this instance to reuse its STT model."""

    def __init__(
        self,
        model: str = "small",
        device: str = "cpu",
        compute_type: str = "int8",
        hook_seconds: float = 15.0,
        download_retries: int = 2,
        keep_media: bool = False,
        resolver: MediaResolver | None = None,
        transcriber: Transcriber | None = None,
        audio_extractor: AudioExtractor | None = None,
    ) -> None:
        self.config = ExtractorConfig(
            hook_seconds, model, device, compute_type, download_retries, keep_media
        )
        self.acquirer = MediaAcquirer(resolver, download_retries)
        self.transcriber = transcriber or FasterWhisperTranscriber(model, device, compute_type)
        self.audio_extractor = audio_extractor or FFmpegAudioExtractor()

    def extract(
        self, source: str | Path | SourceItem, output_dir: str | Path | None = None
    ) -> ExtractionResult:
        item = source if isinstance(source, SourceItem) else SourceItem(str(source))
        result = ExtractionResult(
            source=item,
            status=ExtractionStatus.ACQUISITION_FAILED,
            requested_window_seconds=self.config.hook_seconds,
            transcription_settings={
                "model": self.config.model,
                "device": self.config.device,
                "compute_type": self.config.compute_type,
            },
        )
        with tempfile.TemporaryDirectory(prefix="hook-scout-") as temporary:
            workspace = Path(temporary)
            acquired = self.acquirer.acquire(item.source, workspace)
            result.acquisition_status = acquired.status
            if acquired.status != AcquisitionStatus.ACQUIRED or acquired.path is None:
                result.error = acquired.error or "Media unavailable"
                return result
            try:
                audio = self.audio_extractor.extract(
                    acquired.path, workspace / "opening.wav", self.config.hook_seconds
                )
            except MissingDependencyError as exc:
                result.status, result.error = ExtractionStatus.FFMPEG_MISSING, str(exc)
                return result
            except MediaError as exc:
                result.status, result.error = ExtractionStatus.AUDIO_FAILED, str(exc)
                return result
            try:
                with wave.open(str(audio), "rb") as handle:
                    result.actual_window_seconds = handle.getnframes() / handle.getframerate()
            except (wave.Error, OSError, ZeroDivisionError) as exc:
                result.status, result.error = (
                    ExtractionStatus.AUDIO_FAILED,
                    f"Invalid extracted audio: {exc}",
                )
                return result
            try:
                segments, _ = self.transcriber.transcribe(audio)
                result.segments = segments
                result.transcript = " ".join(segment.text for segment in segments)
                result.status = ExtractionStatus.SUCCESS if segments else ExtractionStatus.NO_SPEECH
            # Backends and caller-supplied transcribers can fail during model loading or iteration.
            except Exception as exc:  # noqa: BLE001
                result.status, result.error = (
                    ExtractionStatus.STT_FAILED,
                    f"Transcription failed: {exc}",
                )
            if self.config.keep_media and acquired.temporary and output_dir:
                try:
                    folder = Path(output_dir)
                    folder.mkdir(parents=True, exist_ok=True)
                    retained = folder / (result_stem(result, 1) + acquired.path.suffix)
                    shutil.copy2(acquired.path, retained)
                    result.media_path = str(retained)
                except OSError as exc:
                    result.error = f"Could not retain media: {exc}"
        return result

    def extract_batch(
        self, items: list[SourceItem], output_dir: str | Path | None = None
    ) -> list[ExtractionResult]:
        results: list[ExtractionResult] = []
        seen: set[str] = set()
        for index, item in enumerate(items, start=1):
            if item.source_id and item.source_id in seen:
                result = ExtractionResult(
                    source=item,
                    status=ExtractionStatus.DUPLICATE,
                    requested_window_seconds=self.config.hook_seconds,
                    transcription_settings={
                        "model": self.config.model,
                        "device": self.config.device,
                        "compute_type": self.config.compute_type,
                    },
                    error=f"Duplicate source ID: {item.source_id}",
                )
            else:
                if item.source_id:
                    seen.add(item.source_id)
                result = self.extract(item, output_dir)
            results.append(result)
            if output_dir is not None:
                export_result(result, output_dir, index)
        return results

    def extract_from_monid(
        self, path: str | Path, output_dir: str | Path | None = None
    ) -> list[ExtractionResult]:
        return self.extract_batch(MonidAdapter().load(path), output_dir)
