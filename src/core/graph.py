from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from src.core.edge import Edge
from src.core.element import Element
from src.core.node import Node

type GraphEvent = Literal[
    "node_added", "node_updated", "node_removed", "edge_added", "cleared"
]
type GraphObserver = Callable[[GraphEvent], None]


class Graph:
    __nodes: list[Node]
    __observers: set[GraphObserver]

    def __init__(self) -> None:
        self.__nodes = []
        self.__observers = set()

    def add_observer(self, observer: GraphObserver):
        self.__observers.add(observer)

    def remove_observer(self, observer: GraphObserver):
        self.__observers.discard(observer)

    def __notify(self, event: GraphEvent):
        for observer in tuple(self.__observers):
            observer(event)

    def get_node(self, id: str | None) -> Node | None:
        return next((n for n in self.__nodes if n.get_id() == id), None)

    def get_nodes(self) -> list[Node]:
        return self.__nodes

    def add_default_node(self):
        self.__nodes.append(Node(f"Node #{len(self.__nodes)}"))
        self.__notify("node_added")

    def add_nodes(self, *nodes: Node):
        self.__nodes.extend(nodes)
        self.__notify("node_added")

    # Example: n1, n2, n3
    # n1 connects to n2
    # n2 connects to n3
    # n3 connects to n1
    def connect_nodes(self, *targets: Node) -> bool:
        # Must at least have 2 nodes
        if len(targets) < 2:
            return False

        successfully_connected = 0
        for i in range(1, len(targets)):
            prev = targets[i - 1] if i < len(targets) - 1 else targets[0]
            curr = targets[i]

            already_connected = any(e for e in prev.get_elements() if e.contains(curr))

            if already_connected:
                continue

            edge = Edge(prev, curr, "left")

            prev.add_element(edge)
            curr.add_element(edge)

            successfully_connected += 1

        if successfully_connected == 0:
            return False

        self.__notify("edge_added")
        return True

    def rename_node(self, node: Node, label: str) -> None:
        if not node or node not in self.__nodes or not label:
            return

        node.set_label(label)
        self.__notify("node_updated")

    def isolate_node(self, node: Node):
        for edge in node.get_elements():
            edge.remove_element(node)

        node.clear_elements()

    def remove_last_node(self) -> None:
        if len(self.__nodes) == 0:
            return

        removed = self.__nodes.pop()
        self.isolate_node(removed)
        self.__notify("node_removed")

    def remove_nodes(self, *nodes: Node) -> None:
        for node in nodes:
            if node not in self.__nodes:
                continue

            self.isolate_node(node)
            for edge in node.get_elements():
                edge.remove_element(node)

            self.__nodes.remove(node)
        self.__notify("node_removed")

    def get_edges(self) -> list[Element]:
        edges: list[Element] = []

        for n in self.__nodes:
            edges.extend(n.get_elements())

        return edges

    def has_edge_between(self, n1: Node, n2: Node) -> bool:
        return any(e for e in n1.get_elements() if e.contains(n2))

    def get_edge_between(self, n1: Node, n2: Node) -> Element | None:
        return next((e for e in n1.get_elements() if e.contains(n2)), None)

    def get_neighbors(self, node: Element) -> list[Element]:
        neighbors: list[Element] = []

        if node.is_single():
            return neighbors

        for edge in node.get_elements():
            opposite = edge.get_next_element(node)

            if opposite:
                neighbors.append(opposite)

        return neighbors

    def clear(self):
        self.__nodes.clear()
        self.__notify("cleared")

    def __str__(self) -> str:
        node_count = f"{len(self.__nodes)} nodes"
        edge_count = f"{len([e for n in self.__nodes for e in n.get_elements()])} edges"

        return f"{node_count}\n{edge_count}"
