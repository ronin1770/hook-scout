import json
from pathlib import Path
from typing import Any

from hook_scout.exceptions import SourceFormatError
from hook_scout.models import SourceItem


class MonidAdapter:
    def load(self, path: str | Path) -> list[SourceItem]:
        file_path = Path(path)
        try:
            data: Any = json.loads(file_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise SourceFormatError(f"Cannot read Monid JSON {file_path}: {exc}") from exc
        if not isinstance(data, dict) or not isinstance(data.get("selected_reels"), list):
            raise SourceFormatError("Monid JSON must contain a selected_reels list")
        items: list[SourceItem] = []
        for index, reel in enumerate(data["selected_reels"]):
            if not isinstance(reel, dict) or not reel.get("reel_id") or not reel.get("reel_url"):
                raise SourceFormatError(f"selected_reels[{index}] needs reel_id and reel_url")
            items.append(
                SourceItem(
                    source=str(reel["reel_url"]),
                    source_id=str(reel["reel_id"]),
                    creator=reel.get("creator"),
                    metadata={
                        k: v for k, v in reel.items() if k not in {"reel_id", "reel_url", "creator"}
                    },
                    source_filename=str(file_path),
                    research_source_file=data.get("source_file"),
                    snapshot_utc=data.get("snapshot_utc"),
                )
            )
        return items
