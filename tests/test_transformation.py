from src.transformation.sources import transform_sources


def test_concept_nodes_are_deduplicated_by_normalized_id():
    sources = [
        _source("src-one", ["RAG", "Vector Search"]),
        _source("src-two", ["rag", "Vector_Search"]),
    ]

    nodes, _ = transform_sources(sources)
    concept_ids = [node["id"] for node in nodes if node["type"] == "Concept"]

    assert concept_ids.count("concept:rag") == 1
    assert concept_ids.count("concept:vector-search") == 1


def test_has_concept_edges_are_generated():
    sources = [_source("src-one", ["RAG", "Embedding"])]

    _, edges = transform_sources(sources)

    assert {
        "source:src-one:HAS_CONCEPT:concept:rag",
        "source:src-one:HAS_CONCEPT:concept:embedding",
    } == {edge["id"] for edge in edges}
    assert all(edge["type"] == "HAS_CONCEPT" for edge in edges)


def test_topic_tool_and_method_edges_are_generated():
    source = _source("src-one", ["RAG"])
    source["topics"] = ["Graph Retrieval"]
    source["tools"] = ["LangChain"]
    source["methods"] = ["Chunking"]

    nodes, edges = transform_sources([source])

    node_ids = {node["id"] for node in nodes}
    edge_by_type = {edge["type"]: edge for edge in edges if edge["type"] != "HAS_CONCEPT"}

    assert "topic:graph-retrieval" in node_ids
    assert "tool:langchain" in node_ids
    assert "method:chunking" in node_ids
    assert edge_by_type["BELONGS_TO_TOPIC"]["target"] == "topic:graph-retrieval"
    assert edge_by_type["USES_TOOL"]["target"] == "tool:langchain"
    assert edge_by_type["EXPLAINS_METHOD"]["target"] == "method:chunking"


def _source(source_id, concepts):
    return {
        "source_id": source_id,
        "source_type": "paper",
        "title": "Test Paper",
        "url": "https://example.com",
        "summary": "Test summary",
        "concepts": concepts,
    }
