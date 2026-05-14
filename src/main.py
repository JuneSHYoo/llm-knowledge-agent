import argparse
from pathlib import Path

from src.ingestion.loader import load_sources
from src.transformation.sources import transform_sources
from src.utils.json_io import write_json


DEFAULT_INPUT = Path("data/raw/sources.json")
DEFAULT_NODES_OUTPUT = Path("data/processed/generated_nodes.json")
DEFAULT_EDGES_OUTPUT = Path("data/processed/generated_edges.json")


def run(
    input_path: str | Path = DEFAULT_INPUT,
    nodes_output: str | Path = DEFAULT_NODES_OUTPUT,
    edges_output: str | Path = DEFAULT_EDGES_OUTPUT,
) -> tuple[list[dict], list[dict]]:
    sources = load_sources(input_path)
    nodes, edges = transform_sources(sources)
    write_json(nodes_output, nodes)
    write_json(edges_output, edges)
    return nodes, edges


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate graph-ready JSON from raw sources.")
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    parser.add_argument("--nodes-output", default=str(DEFAULT_NODES_OUTPUT))
    parser.add_argument("--edges-output", default=str(DEFAULT_EDGES_OUTPUT))
    args = parser.parse_args()

    nodes, edges = run(args.input, args.nodes_output, args.edges_output)
    print(f"Generated {len(nodes)} nodes and {len(edges)} edges.")


if __name__ == "__main__":
    main()
