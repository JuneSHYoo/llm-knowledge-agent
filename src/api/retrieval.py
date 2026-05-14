from typing import Any

from src.api.graph_store import GraphStore


def answer_query(query: str, graph: GraphStore) -> dict[str, Any]:
    keywords = _extract_keywords(query)
    matched_concepts = _find_matching_concepts(keywords, graph.nodes)
    matched_concept_ids = {concept["id"] for concept in matched_concepts}

    supporting_edges = [
        edge
        for edge in graph.edges
        if edge["type"] == "HAS_CONCEPT" and edge["target"] in matched_concept_ids
    ]
    related_sources = [
        graph.nodes_by_id[edge["source"]]
        for edge in supporting_edges
        if edge["source"] in graph.nodes_by_id
    ]

    return {
        "query": query,
        "matched_concepts": matched_concepts,
        "related_sources": _dedupe_by_id(related_sources),
        "supporting_edges": supporting_edges,
    }


def _extract_keywords(query: str) -> list[str]:
    return [
        token.strip(".,?!:;()[]{}\"'").lower()
        for token in query.split()
        if token.strip(".,?!:;()[]{}\"'")
    ]


def _find_matching_concepts(keywords: list[str], nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not keywords:
        return []

    matched = []
    for node in nodes:
        if node["type"] != "Concept":
            continue
        name = node["name"].lower()
        node_id = node["id"].lower()
        if any(keyword in name or keyword in node_id for keyword in keywords):
            matched.append(node)
    return matched


def _dedupe_by_id(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen = {}
    for item in items:
        seen.setdefault(item["id"], item)
    return list(seen.values())
