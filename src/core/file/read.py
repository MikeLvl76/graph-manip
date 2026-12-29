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

        if "graph" not in data:
            return

        g = Graph()

        if "nodes" in data["graph"]:
            nodes.extend(data.get("graph").get("nodes"))

        if "edges" in data["graph"]:
            edges.extend(data.get("graph").get("edges"))

        inserted_nodes: list[tuple[str, Node]] = []

        def already_inserted(alias: str):
            return any(a for (a, _) in inserted_nodes if a == alias)

        for e in edges:
            if not e or "source" not in e or "dest" not in e:
                continue

            source_alias: str = e.get("source")
            dest_alias: str = e.get("dest")

            if already_inserted(source_alias) and not already_inserted(dest_alias):
                source_node = next(n for (a, n) in inserted_nodes if a == source_alias)
                dest_node = next(
                    (n for n in nodes if n.get("alias") == dest_alias), None
                )

                if not source_node or not dest_node:
                    continue

                n2 = Node(dest_node.get("label"), edges=())
                g.add_node(n2)

                edge: Edge | None = g.connect_nodes_by_id(
                    source_node.get_id(), n2.get_id()
                )

                if not edge:
                    continue

                g.add_edge(edge)

                inserted_nodes.extend([(dest_alias, n2)])

            elif not already_inserted(source_alias) and already_inserted(dest_alias):
                source_node = next(
                    (n for n in nodes if n.get("alias") == source_alias), None
                )
                dest_node = next(n for (a, n) in inserted_nodes if a == dest_alias)

                if not source_node or not dest_node:
                    continue

                n1 = Node(source_node.get("label"), edges=())
                g.add_node(n1)

                edge: Edge | None = g.connect_nodes_by_id(
                    n1.get_id(), dest_node.get_id()
                )

                if not edge:
                    continue

                g.add_edge(edge)

                inserted_nodes.extend([(source_alias, n1)])

            elif not already_inserted(source_alias) and not already_inserted(
                dest_alias
            ):
                source_node = next(
                    (n for n in nodes if n.get("alias") == source_alias), None
                )
                dest_node = next(
                    (n for n in nodes if n.get("alias") == dest_alias), None
                )

                if not source_node or not dest_node:
                    continue

                n1 = Node(source_node.get("label"), edges=())
                n2 = Node(dest_node.get("label"), edges=())
                g.add_node(n1)
                g.add_node(n2)

                edge: Edge | None = g.connect_nodes_by_id(n1.get_id(), n2.get_id())

                if not edge:
                    continue

                g.add_edge(edge)

                inserted_nodes.extend([(source_alias, n1), (dest_alias, n2)])

            elif already_inserted(source_alias) and already_inserted(dest_alias):
                source_node = next(n for (a, n) in inserted_nodes if a == source_alias)
                dest_node = next(n for (a, n) in inserted_nodes if a == dest_alias)

                if not source_node or not dest_node:
                    continue

                edge: Edge | None = g.connect_nodes_by_id(
                    source_node.get_id(), dest_node.get_id()
                )

                if not edge:
                    continue

                g.add_edge(edge)

        return g

    except json.JSONDecodeError:
        print("Error: Invalid JSON format in the file.")
        return None
