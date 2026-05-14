import json

from src.main import run


NODE_FIELDS = {"id", "type", "name", "source_type", "url", "summary", "properties"}
EDGE_FIELDS = {"id", "source", "target", "type", "properties"}


def test_generated_graph_matches_manual_sample_structure(tmp_path):
    generated_nodes_path = tmp_path / "generated_nodes.json"
    generated_edges_path = tmp_path / "generated_edges.json"

    run(
        input_path="data/raw/sources.json",
        nodes_output=generated_nodes_path,
        edges_output=generated_edges_path,
    )

    manual_nodes = _load_json("data/processed/nodes.json")
    manual_edges = _load_json("data/processed/edges.json")
    generated_nodes = _load_json(generated_nodes_path)
    generated_edges = _load_json(generated_edges_path)

    assert _ids(generated_nodes) == _ids(manual_nodes)
    assert _ids(generated_edges) == _ids(manual_edges)
    assert all(set(node) == NODE_FIELDS for node in generated_nodes)
    assert all(set(edge) == EDGE_FIELDS for edge in generated_edges)
    assert _has_no_duplicate_ids(generated_nodes)
    assert _has_no_duplicate_ids(generated_edges)
    assert _edges_reference_existing_nodes(generated_nodes, generated_edges)


def _load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def _ids(items):
    return {item["id"] for item in items}


def _has_no_duplicate_ids(items):
    ids = [item["id"] for item in items]
    return len(ids) == len(set(ids))


def _edges_reference_existing_nodes(nodes, edges):
    node_ids = _ids(nodes)
    return all(edge["source"] in node_ids and edge["target"] in node_ids for edge in edges)
