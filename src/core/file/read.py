import json
from typing import IO, Any

from src.core.edge import Edge
from src.core.file.types import JsonData, JsonEdge, JsonNode
from src.core.graph import Graph
from src.core.node import Node

__all__ = ["read_graph"]


def read_graph(file: IO[Any]) -> Graph | None:
    try:
        g: Graph | None = None
        nodes: list[JsonNode] = []
        edges: list[JsonEdge] = []

        data: JsonData = json.load(file)

        if "graph" in data:
            g = Graph()

        if "nodes" in data["graph"]:
            nodes.extend(data.get("graph").get("nodes"))

        if "edges" in data["graph"]:
            edges.extend(data.get("graph").get("edges"))

        for e in edges:
            if not e or "source" not in e or "dest" not in e or not g:
                continue

            source_alias: str = e["source"]
            dest_alias: str = e["dest"]

            matches = list(
                filter(
                    lambda n: n.get("alias") in (source_alias, dest_alias),
                    nodes,
                )
            )

            if len(matches) != 2:
                continue

            source = matches[0] if matches[0]["alias"] == source_alias else matches[1]
            dest = matches[0] if matches[0]["alias"] == dest_alias else matches[1]

            n1 = Node(source.get("label"))
            n2 = Node(dest.get("label"))

            g.add_node(n1)
            g.add_node(n2)

            edge: Edge | None = g.connect_nodes_by_id(n1.get_id(), n2.get_id())

            if not edge:
                continue

            g.add_edge(edge)

        return g

    except json.JSONDecodeError:
        print("Error: Invalid JSON format in the file.")
        return None
