from hook_scout.media.acquire import MediaAcquirer
from hook_scout.media.yt_dlp import YtDlpResolver
from hook_scout.models import AcquisitionStatus


def test_reel_page_needs_resolver(tmp_path):
    url = "https://www.instagram.com/reel/example/"
    result = MediaAcquirer().acquire(url, tmp_path)
    assert result.status == AcquisitionStatus.UNSUPPORTED
    assert YtDlpResolver().supports(url)


def test_non_reel_page_is_not_resolved():
    resolver = YtDlpResolver()
    assert not resolver.supports("https://www.instagram.com/p/example/")
    assert not resolver.supports("https://example.com/reel/example/")
