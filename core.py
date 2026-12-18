from __future__ import annotations

from collections.abc import Callable
from typing import Any, Literal

from uuid_extensions import uuid7str

type Edge_Direction = Literal["left", "right"]
type GraphEvent = Literal[
    "node_added", "node_updated", "node_removed", "edge_added", "cleared"
]
type GraphObserver = Callable[[GraphEvent], None]


class Node:
    __id: str
    __label: str
    __value: Any | None
    __edges: list[Edge]

    def __init__(self, label: str, value: Any | None = None) -> None:
        id = uuid7str()
        self.__id = id[id.rindex("-") + 1 :]
        self.__label = label
        self.__value = value
        self.__edges = []

    def id(self):
        return self.__id

    def label(self):
        return self.__label

    def value(self):
        return self.__value

    def edge(self, index: int):
        return self.__edges[index]

    def edges(self):
        return self.__edges

    def update_label(self, label: str):
        self.__label = label

    def update_value(self, value: Any):
        self.__value = value

    def add(self, edge: Edge):
        self.__edges.append(edge)

    def copy(self) -> Node:
        n = Node(self.__label, self.__value)
        n.__edges = self.__edges[:]

        for edge in n.__edges:
            if edge.has_dest(self):
                edge.set_dest(n)

            elif edge.has_source(self):
                edge.set_source(n)

        return n

    def edge_between(self, node: Node):
        return next(
            (
                e
                for e in self.__edges
                if (e.has_source(self) or e.has_dest(self))
                and (e.has_source(node) or e.has_dest(node))
            ),
            None,
        )

    def has_connections(self):
        return len(self.__edges) > 0

    def connections(self):
        return filter(lambda e: e.has_source(self) or e.has_dest(self), self.__edges)

    def neighbors(self):
        neighbors: list[Node] = []
        if len(self.__edges) == 0:
            return neighbors

        neighbors: list[Node] = []
        for e in self.edges():
            if e.has_dest(self):
                neighbors.append(e.source())

            elif e.has_source(self):
                neighbors.append(e.dest())

        return neighbors

    def connected_to(self, node: Node):
        return any(
            e
            for e in self.__edges
            if (e.has_source(self) or e.has_dest(self))
            and (e.has_source(node) or e.has_dest(node))
        )

    def connect(
        self, node: Node, direction: Edge_Direction, weight: float = 0
    ) -> Edge | None:
        if node.id() == self.__id or self.connected_to(node):
            return None

        edge = Edge(self, node, direction, weight)
        self.__edges.append(edge)
        return edge

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Node):
            return False

        return self.__id == value.id()

    def __ne__(self, value: object) -> bool:
        if not isinstance(value, Node):
            return True

        return self.__id != value.id()

    def __str__(self) -> str:
        return f"Node: (#{self.__id}, name={self.__label}, {len(self.__edges)} connection(s))"


class Edge:
    __id: str
    __source: Node
    __dest: Node
    __weight: float
    __direction: Edge_Direction

    def __init__(
        self,
        n1: Node,
        n2: Node,
        direction: Edge_Direction,
        weight: float = 0,
    ) -> None:
        id = uuid7str()
        self.__id = id[id.rindex("-") + 1 :]
        self.__source = n2 if direction == "left" else n1
        self.__dest = n1 if direction == "left" else n2
        self.__direction = direction
        self.__weight = weight

        self.__source.add(self)
        self.__dest.add(self)

    def id(self):
        return self.__id

    def source(self):
        return self.__source

    def dest(self):
        return self.__dest

    def weight(self):
        return self.__weight

    def direction(self):
        return self.__direction

    def set_source(self, node: Node):
        self.__source = node

    def set_dest(self, node: Node):
        self.__dest = node

    def set_weight(self, weight: float = 0.0):
        self.__weight = weight

    def set_direction(self, direction: Edge_Direction):
        self.__direction = direction

    def has_source(self, node: Node):
        return self.__source.id() == node.id()

    def has_dest(self, node: Node):
        return self.__dest.id() == node.id()

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Edge):
            return False

        return self.__source == value.source() and self.__dest == value.dest()

    def __ne__(self, value: object) -> bool:
        if not isinstance(value, Edge):
            return True

        return self.__source != value.source() or self.__dest != value.dest()

    def __str__(self) -> str:
        return f"({self.__source.label()}) ---{'<' if self.__direction == 'left' else '>'}--- ({self.__dest.label()})"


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

            self.__nodes.remove(node)
        self.__notify("node_removed")

    def add_edges(self, *edges: Edge):
        self.__edges.extend(edges)
        self.__notify("edge_added")

    def connect(self, source: Node, dest: Node, direction: Edge_Direction):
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
