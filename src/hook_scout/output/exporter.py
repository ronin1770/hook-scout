import json
import re
from pathlib import Path

from hook_scout.models import ExtractionResult


def result_stem(result: ExtractionResult, index: int) -> str:
    raw = result.source.source_id or f"item-{index:04d}"
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", raw).strip("._")
    return safe or f"item-{index:04d}"


def export_result(
    result: ExtractionResult, directory: str | Path, index: int = 1
) -> tuple[Path, Path]:
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    stem = result_stem(result, index)
    if result.status.value == "duplicate_source_id":
        stem = f"{stem}-duplicate-{index:04d}"
    json_path, txt_path = folder / f"{stem}.json", folder / f"{stem}.txt"
    json_path.write_text(
        json.dumps(result.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    txt_path.write_text(
        f"Source: {result.source.source}\nStatus: {result.status.value}\n\n{result.transcript}\n",
        encoding="utf-8",
    )
    return json_path, txt_path
