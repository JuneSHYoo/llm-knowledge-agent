import json
from pathlib import Path
from typing import Any


REQUIRED_SOURCE_FIELDS = ("source_id", "source_type", "title", "url", "summary")
OPTIONAL_LIST_FIELDS = ("concepts", "topics", "tools", "methods")


def load_sources(path: str | Path) -> list[dict[str, Any]]:
    source_path = Path(path)
    with source_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("sources.json must contain a JSON array.")

    return [_normalize_source(item, index) for index, item in enumerate(data)]


def _normalize_source(item: Any, index: int) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise ValueError(f"Source item at index {index} must be an object.")

    missing_fields = [field for field in REQUIRED_SOURCE_FIELDS if field not in item]
    if missing_fields:
        raise ValueError(f"Source item at index {index} is missing: {', '.join(missing_fields)}")

    normalized = dict(item)
    for field in OPTIONAL_LIST_FIELDS:
        values = normalized.get(field, [])
        if values is None:
            values = []
        if not isinstance(values, list):
            raise ValueError(f"Source item at index {index} has non-list {field}.")
        normalized[field] = values

    return normalized
