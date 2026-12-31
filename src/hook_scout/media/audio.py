import shutil
import subprocess
from pathlib import Path
from typing import Protocol

from hook_scout.exceptions import MediaError, MissingDependencyError


class AudioExtractor(Protocol):
    def extract(self, media: Path, destination: Path, seconds: float) -> Path: ...


class FFmpegAudioExtractor:
    def extract(self, media: Path, destination: Path, seconds: float) -> Path:
        if not shutil.which("ffmpeg"):
            raise MissingDependencyError("FFmpeg is required. Install ffmpeg and add it to PATH")
        command = [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(media),
            "-t",
            str(seconds),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(destination),
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=180, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise MediaError(f"FFmpeg could not process media: {exc}") from exc
        if result.returncode or not destination.is_file() or destination.stat().st_size == 0:
            raise MediaError(f"FFmpeg audio extraction failed: {result.stderr.strip()[:500]}")
        return destination
