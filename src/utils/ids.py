import re


def normalize_name(value: str) -> str:
    normalized = value.strip().lower()
    normalized = re.sub(r"[\s_]+", "-", normalized)
    normalized = re.sub(r"-+", "-", normalized)
    return normalized


def source_node_id(source_id: str) -> str:
    return f"source:{source_id}"


def concept_node_id(concept_name: str) -> str:
    return f"concept:{normalize_name(concept_name)}"


def topic_node_id(topic_name: str) -> str:
    return f"topic:{normalize_name(topic_name)}"


def tool_node_id(tool_name: str) -> str:
    return f"tool:{normalize_name(tool_name)}"


def method_node_id(method_name: str) -> str:
    return f"method:{normalize_name(method_name)}"


def edge_id(source: str, relationship_type: str, target: str) -> str:
    return f"{source}:{relationship_type}:{target}"
