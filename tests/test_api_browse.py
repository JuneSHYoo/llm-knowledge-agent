from fastapi.testclient import TestClient

from src.api.app import app


client = TestClient(app)


def test_concept_list_endpoint_returns_sorted_concepts():
    response = client.get("/graph/concepts")

    assert response.status_code == 200
    concepts = response.json()
    assert concepts
    assert all(concept["type"] == "Concept" for concept in concepts)
    assert [concept["name"] for concept in concepts] == sorted(
        [concept["name"] for concept in concepts],
        key=str.lower,
    )


def test_concept_detail_endpoint_returns_connected_sources_and_edges():
    response = client.get("/graph/concepts/concept:graphrag")

    assert response.status_code == 200
    data = response.json()
    assert data["concept"]["id"] == "concept:graphrag"
    assert len(data["connected_sources"]) == 4
    assert len(data["supporting_edges"]) == 4
    assert all(edge["type"] == "HAS_CONCEPT" for edge in data["supporting_edges"])
    assert all(edge["target"] == "concept:graphrag" for edge in data["supporting_edges"])


def test_source_detail_endpoint_returns_connected_concepts_and_edges():
    response = client.get("/graph/sources/source:src-doc-ms-graphrag")

    assert response.status_code == 200
    data = response.json()
    concept_ids = {concept["id"] for concept in data["connected_concepts"]}

    assert data["source"]["id"] == "source:src-doc-ms-graphrag"
    assert "concept:graphrag" in concept_ids
    assert "concept:knowledge-graph" in concept_ids
    assert len(data["supporting_edges"]) == 5
    assert all(edge["source"] == "source:src-doc-ms-graphrag" for edge in data["supporting_edges"])


def test_visualization_endpoint_returns_vis_network_shape():
    response = client.get("/graph/visualization")

    assert response.status_code == 200
    data = response.json()
    assert set(data) == {"nodes", "edges"}
    assert len(data["nodes"]) == 28
    assert len(data["edges"]) == 39
    assert {"id", "label", "title", "group", "type"} <= set(data["nodes"][0])
    assert {"id", "from", "to", "label", "type"} <= set(data["edges"][0])
