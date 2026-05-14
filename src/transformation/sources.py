from typing import Any

from src.graph.collection import dedupe_by_id, validate_edge_references
from src.utils.ids import (
    concept_node_id,
    edge_id,
    method_node_id,
    source_node_id,
    tool_node_id,
    topic_node_id,
)


HAS_CONCEPT = "HAS_CONCEPT"
BELONGS_TO_TOPIC = "BELONGS_TO_TOPIC"
USES_TOOL = "USES_TOOL"
EXPLAINS_METHOD = "EXPLAINS_METHOD"
ORIGIN = "data/raw/sources.json"

RELATED_FIELD_MAPPINGS = (
    ("concepts", "Concept", concept_node_id, HAS_CONCEPT),
    ("topics", "Topic", topic_node_id, BELONGS_TO_TOPIC),
    ("tools", "Tool", tool_node_id, USES_TOOL),
    ("methods", "Method", method_node_id, EXPLAINS_METHOD),
)


def transform_sources(sources: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    for source in sources:
        source_node = build_source_node(source)
        nodes.append(source_node)

        for field, node_type, id_builder, relationship_type in RELATED_FIELD_MAPPINGS:
            for value in source.get(field, []):
                if not isinstance(value, str) or not value.strip():
                    continue
                related_node = build_related_node(value, node_type, id_builder)
                nodes.append(related_node)
                edges.append(build_source_relationship_edge(source_node["id"], relationship_type, related_node["id"]))

    unique_nodes = dedupe_by_id(nodes)
    unique_edges = dedupe_by_id(edges)
    validate_edge_references(unique_nodes, unique_edges)
    return unique_nodes, unique_edges


def build_source_node(source: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": source_node_id(source["source_id"]),
        "type": "KnowledgeSource",
        "name": source["title"],
        "source_type": source["source_type"],
        "url": source["url"],
        "summary": source["summary"],
        "properties": {
            "source_id": source["source_id"],
        },
    }


def build_concept_node(concept_name: str) -> dict[str, Any]:
    return build_related_node(concept_name, "Concept", concept_node_id)


def build_related_node(name: str, node_type: str, id_builder) -> dict[str, Any]:
    return {
        "id": id_builder(name),
        "type": node_type,
        "name": name.strip(),
        "source_type": None,
        "url": None,
        "summary": "",
        "properties": {},
    }


def build_has_concept_edge(source_id: str, concept_id: str) -> dict[str, Any]:
    return build_source_relationship_edge(source_id, HAS_CONCEPT, concept_id)


def build_source_relationship_edge(source_id: str, relationship_type: str, target_id: str) -> dict[str, Any]:
    return {
        "id": edge_id(source_id, relationship_type, target_id),
        "source": source_id,
        "target": target_id,
        "type": relationship_type,
        "properties": {
            "origin": ORIGIN,
        },
    }
