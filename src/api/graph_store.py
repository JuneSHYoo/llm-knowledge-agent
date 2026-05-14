import json
from pathlib import Path
from typing import Any


DEFAULT_NODES_PATH = Path("data/processed/generated_nodes.json")
DEFAULT_EDGES_PATH = Path("data/processed/generated_edges.json")


class GraphStore:
    def __init__(
        self,
        nodes_path: str | Path = DEFAULT_NODES_PATH,
        edges_path: str | Path = DEFAULT_EDGES_PATH,
    ) -> None:
        self.nodes_path = Path(nodes_path)
        self.edges_path = Path(edges_path)
        self.nodes = _load_json_array(self.nodes_path)
        self.edges = _load_json_array(self.edges_path)
        self.nodes_by_id = {node["id"]: node for node in self.nodes}

    def summary(self) -> dict[str, Any]:
        node_counts = _count_by_type(self.nodes)
        edge_counts = _count_by_type(self.edges)
        return {
            "node_count": len(self.nodes),
            "edge_count": len(self.edges),
            "node_counts": node_counts,
            "edge_counts": edge_counts,
        }

    def concepts(self) -> list[dict[str, Any]]:
        return sorted(
            [node for node in self.nodes if node["type"] == "Concept"],
            key=lambda node: node["name"].lower(),
        )

    def sources(self) -> list[dict[str, Any]]:
        return sorted(
            [node for node in self.nodes if node["type"] == "KnowledgeSource"],
            key=lambda node: node["name"].lower(),
        )

    def concept_detail(self, concept_id: str) -> dict[str, Any] | None:
        concept = self.nodes_by_id.get(concept_id)
        if not concept or concept["type"] != "Concept":
            return None

        supporting_edges = [
            edge
            for edge in self.edges
            if edge["type"] == "HAS_CONCEPT" and edge["target"] == concept_id
        ]
        connected_sources = [
            self.nodes_by_id[edge["source"]]
            for edge in supporting_edges
            if edge["source"] in self.nodes_by_id
        ]
        return {
            "concept": concept,
            "connected_sources": sorted(connected_sources, key=lambda node: node["name"].lower()),
            "supporting_edges": supporting_edges,
        }

    def source_detail(self, source_id: str) -> dict[str, Any] | None:
        source = self.nodes_by_id.get(source_id)
        if not source or source["type"] != "KnowledgeSource":
            return None

        supporting_edges = [
            edge
            for edge in self.edges
            if edge["type"] == "HAS_CONCEPT" and edge["source"] == source_id
        ]
        connected_concepts = [
            self.nodes_by_id[edge["target"]]
            for edge in supporting_edges
            if edge["target"] in self.nodes_by_id
        ]
        return {
            "source": source,
            "connected_concepts": sorted(connected_concepts, key=lambda node: node["name"].lower()),
            "supporting_edges": supporting_edges,
        }

    def visualization(self) -> dict[str, list[dict[str, Any]]]:
        return {
            "nodes": [_visualization_node(node) for node in self.nodes],
            "edges": [_visualization_edge(edge) for edge in self.edges if edge["type"] == "HAS_CONCEPT"],
        }


def _load_json_array(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON array.")
    return data


def _count_by_type(items: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        item_type = item["type"]
        counts[item_type] = counts.get(item_type, 0) + 1
    return counts


def _visualization_node(node: dict[str, Any]) -> dict[str, Any]:
    group = "concept" if node["type"] == "Concept" else "source"
    return {
        "id": node["id"],
        "label": node["name"],
        "title": node["summary"] or node["id"],
        "group": group,
        "type": node["type"],
    }


def _visualization_edge(edge: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": edge["id"],
        "from": edge["source"],
        "to": edge["target"],
        "label": edge["type"],
        "type": edge["type"],
    }
