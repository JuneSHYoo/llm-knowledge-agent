from typing import Any


def dedupe_by_id(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: dict[str, dict[str, Any]] = {}
    for item in items:
        seen.setdefault(item["id"], item)
    return list(seen.values())


def validate_edge_references(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> None:
    node_ids = {node["id"] for node in nodes}
    missing = [
        edge["id"]
        for edge in edges
        if edge["source"] not in node_ids or edge["target"] not in node_ids
    ]
    if missing:
        raise ValueError(f"Edges reference missing nodes: {', '.join(missing)}")
