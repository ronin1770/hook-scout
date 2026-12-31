import json

import pytest

from hook_scout.exceptions import SourceFormatError
from hook_scout.sources.monid import MonidAdapter


def test_monid_preserves_selected_metadata(tmp_path):
    path = tmp_path / "sample.json"
    path.write_text(
        json.dumps(
            {
                "snapshot_utc": "2026-12-31T05:14:47+00:00",
                "source_file": "research/original.json",
                "selected_reels": [
                    {
                        "reel_id": "123",
                        "reel_url": "https://www.instagram.com/reel/example/",
                        "creator": "creator",
                        "views": 100,
                        "video_url_available": True,
                        "opening_observation_status": "not_observed",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    item = MonidAdapter().load(path)[0]
    assert item.source_id == "123"
    assert item.metadata["views"] == 100
    assert item.metadata["opening_observation_status"] == "not_observed"
    assert item.snapshot_utc == "2026-12-31T05:14:47+00:00"
    assert item.research_source_file == "research/original.json"


def test_monid_rejects_missing_id(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text('{"selected_reels":[{"reel_url":"https://example.com"}]}')
    with pytest.raises(SourceFormatError):
        MonidAdapter().load(path)
