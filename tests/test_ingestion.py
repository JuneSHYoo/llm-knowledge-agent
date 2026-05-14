import json

from src.ingestion.loader import load_sources


def test_load_sources_adds_missing_optional_lists(tmp_path):
    source_file = tmp_path / "sources.json"
    source_file.write_text(
        json.dumps(
            [
                {
                    "source_id": "src-test",
                    "source_type": "paper",
                    "title": "Test Paper",
                    "url": "https://example.com",
                    "summary": "Test summary",
                }
            ]
        ),
        encoding="utf-8",
    )

    sources = load_sources(source_file)

    assert sources[0]["concepts"] == []
    assert sources[0]["topics"] == []
    assert sources[0]["tools"] == []
    assert sources[0]["methods"] == []
