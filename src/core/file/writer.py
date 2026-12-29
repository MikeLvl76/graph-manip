import json

from src.core.file.types import JsonData, JsonEdge, JsonNode
from src.core.graph import Graph


def write_graph(g: Graph) -> str:

    nodes: list[JsonNode] = []
    edges: list[JsonEdge] = []

    for node in g.get_nodes():
        n: JsonNode = {"alias": node.get_id()}

        label = node.get_label()

        if label is not None:
            n["label"] = label

        nodes.append(n)

    for edge in g.get_edges():
        source = edge.get_endpoint("source")
        dest = edge.get_endpoint("dest")

        edges.append({"source": source, "dest": dest})

    data: JsonData = {"graph": {"nodes": nodes, "edges": edges}}

    return json.dumps(data, indent=2, default=str)
