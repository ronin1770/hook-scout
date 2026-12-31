import shutil
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from hook_scout.media.base import Acquisition, MediaResolver
from hook_scout.models import AcquisitionStatus


class MediaAcquirer:
    def __init__(self, resolver: MediaResolver | None = None, retries: int = 2):
        self.resolver = resolver
        self.retries = retries

    def acquire(self, source: str, workspace: Path) -> Acquisition:
        parsed = urlparse(source)
        if parsed.scheme not in {"http", "https"}:
            path = Path(source).expanduser()
            if not path.is_file():
                return Acquisition(
                    AcquisitionStatus.UNAVAILABLE, error=f"Local file does not exist: {path}"
                )
            return Acquisition(AcquisitionStatus.ACQUIRED, path=path)
        if self.resolver and self.resolver.supports(source):
            return self.resolver.acquire(source, workspace / "resolved")
        if parsed.hostname in {"instagram.com", "www.instagram.com"}:
            return Acquisition(
                AcquisitionStatus.UNSUPPORTED,
                error="Install hook-scout[resolve] for Reel page URLs",
            )
        suffix = Path(parsed.path).suffix.lower()
        destination = workspace / (
            "download"
            + (
                suffix
                if suffix in {".mp4", ".mov", ".m4a", ".mp3", ".wav", ".webm", ".ogg"}
                else ".media"
            )
        )
        for attempt in range(self.retries + 1):
            try:
                request = Request(source, headers={"User-Agent": "hook-scout/0.1"})
                with urlopen(request, timeout=30) as response, destination.open("wb") as output:
                    content_type = response.headers.get_content_type()
                    if content_type in {"text/html", "application/xhtml+xml", "application/json"}:
                        return Acquisition(
                            AcquisitionStatus.UNSUPPORTED,
                            error="URL returned a page or JSON, not direct media",
                        )
                    shutil.copyfileobj(response, output)
                if destination.stat().st_size == 0:
                    return Acquisition(AcquisitionStatus.FAILED, error="Downloaded media is empty")
                return Acquisition(AcquisitionStatus.ACQUIRED, path=destination, temporary=True)
            except HTTPError as exc:
                if exc.code not in {429, 500, 502, 503, 504} or attempt == self.retries:
                    return Acquisition(
                        AcquisitionStatus.UNAVAILABLE, error=f"Media URL returned HTTP {exc.code}"
                    )
            except (URLError, TimeoutError, OSError) as exc:
                if attempt == self.retries:
                    return Acquisition(
                        AcquisitionStatus.FAILED, error=f"Media download failed: {exc}"
                    )
            time.sleep(min(2**attempt, 4))
        return Acquisition(AcquisitionStatus.FAILED, error="Media download failed")
