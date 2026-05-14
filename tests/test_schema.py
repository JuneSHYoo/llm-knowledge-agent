from src.transformation.sources import transform_sources


NODE_FIELDS = {"id", "type", "name", "source_type", "url", "summary", "properties"}
EDGE_FIELDS = {"id", "source", "target", "type", "properties"}


def test_generated_node_and_edge_schema_validity():
    sources = [
        {
            "source_id": "src-one",
            "source_type": "documentation",
            "title": "Embeddings Guide",
            "url": "https://example.com",
            "summary": "A short guide.",
            "concepts": ["Embedding"],
        }
    ]

    nodes, edges = transform_sources(sources)
    node_ids = {node["id"] for node in nodes}

    assert all(set(node) == NODE_FIELDS for node in nodes)
    assert all(set(edge) == EDGE_FIELDS for edge in edges)
    assert all(edge["source"] in node_ids and edge["target"] in node_ids for edge in edges)
    assert nodes[0]["properties"]["source_id"] == "src-one"
