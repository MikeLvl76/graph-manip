from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from src.core.element import Edge, EdgeDirection, Node

type GraphEvent = Literal[
    "node_added", "node_updated", "node_removed", "edge_added", "cleared"
]
type GraphObserver = Callable[[GraphEvent], None]


class Graph:
    __nodes: list[Node]
    __edges: list[Edge]
    __observers: set[GraphObserver]

    def __init__(self) -> None:
        self.__nodes = []
        self.__edges = []
        self.__observers = set()

    def add_observer(self, observer: GraphObserver):
        self.__observers.add(observer)

    def remove_observer(self, observer: GraphObserver):
        self.__observers.discard(observer)

    def __notify(self, event: GraphEvent):
        for observer in tuple(self.__observers):
            observer(event)

    def node(self, index: int):
        return self.__nodes[index]

    def node_by_id(self, id: str | None) -> Node | None:
        return next((n for n in self.__nodes if n.id() == id), None)

    def nodes(self):
        return self.__nodes

    def edge(self, index: int):
        return self.__edges[index]

    def edges(self):
        return self.__edges

    def add_node(self):
        self.__nodes.append(Node(f"Node #{len(self.__nodes)}"))
        self.__notify("node_added")

    def add_nodes(self, *nodes: Node):
        self.__nodes.extend(nodes)
        self.__notify("node_added")

    def remove_node(self):
        self.__nodes.pop()
        self.__notify("node_removed")

    def remove_nodes(self, *nodes: Node):
        for node in nodes:
            if node not in self.__nodes:
                continue

            # TODO: remove connected edges to node
            self.__nodes.remove(node)
        self.__notify("node_removed")

    def add_edges(self, *edges: Edge):
        self.__edges.extend(edges)
        self.__notify("edge_added")

    def connect(self, source: Node, dest: Node, direction: EdgeDirection):
        exists = source in self.__nodes and dest in self.__nodes

        if not exists or source.connected_to(dest):
            pass

        edge = source.connect(dest, direction)
        if edge:
            self.__edges.append(edge)

    def rename_node(self, node: Node, label: str):
        if node not in self.__nodes:
            return

        node.update_label(label)
        self.__notify("node_updated")

    def clear(self):
        self.__nodes.clear()
        self.__edges.clear()
        self.__notify("cleared")

    def __str__(self) -> str:
        return "\n".join([str(e) for e in self.__edges])
