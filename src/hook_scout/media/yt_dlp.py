from pathlib import Path
from urllib.parse import urlparse

from hook_scout.media.base import Acquisition
from hook_scout.models import AcquisitionStatus


class YtDlpResolver:
    """Resolve public Instagram Reel pages without credentials or access bypasses."""

    def __init__(self, retries: int = 2):
        self.retries = retries

    def supports(self, url: str) -> bool:
        parsed = urlparse(url)
        return (
            parsed.scheme in {"http", "https"}
            and parsed.hostname in {"instagram.com", "www.instagram.com"}
            and parsed.path.startswith("/reel/")
        )

    def acquire(self, url: str, destination: Path) -> Acquisition:
        try:
            import yt_dlp
        except ImportError:
            return Acquisition(
                AcquisitionStatus.UNSUPPORTED,
                error="Install hook-scout[resolve] to resolve Reel pages",
            )
        try:
            with yt_dlp.YoutubeDL(
                {
                    "quiet": True,
                    "no_warnings": True,
                    "noplaylist": True,
                    "outtmpl": str(destination.with_suffix(".%(ext)s")),
                    "skip_download": False,
                    "ignoreerrors": False,
                    "retries": self.retries,
                    "fragment_retries": self.retries,
                }
            ) as downloader:
                downloader.extract_info(url, download=True)
                matches = list(destination.parent.glob(destination.name + ".*"))
            if not matches:
                return Acquisition(
                    AcquisitionStatus.FAILED, error="Resolver returned no media file"
                )
            return Acquisition(AcquisitionStatus.ACQUIRED, path=matches[0], temporary=True)
        except (yt_dlp.utils.YoutubeDLError, OSError) as exc:
            return Acquisition(
                AcquisitionStatus.UNAVAILABLE, error=f"Reel page could not be accessed: {exc}"
            )
