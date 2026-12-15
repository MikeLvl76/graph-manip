from __future__ import annotations

from typing import Any, Literal

from uuid_extensions import uuid7str

type Edge_Direction = Literal["left", "right"]


class Node:
    __id: str
    __value: Any
    __edges: list[Edge]

    def __init__(self, value: Any) -> None:
        self.__id = uuid7str()
        self.__value = value
        self.__edges = []

    def id(self):
        return self.__id

    def value(self):
        return self.__value

    def edge(self, index: int):
        return self.__edges[index]

    def edges(self):
        return self.__edges

    def update_value(self, value: Any):
        self.__value = value

    def add(self, edge: Edge):
        self.__edges.append(edge)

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

    def has_neighbors(self):
        return len(self.__edges) > 0

    def neighbors(self):
        return filter(lambda e: e.has_source(self) or e.has_dest(self), self.__edges)

    def connected_to(self, node: Node):
        return any(
            e
            for e in self.__edges
            if (e.has_source(self) or e.has_dest(self))
            and (e.has_source(node) or e.has_dest(node))
        )

    def connect(self, node: Node, direction: Edge_Direction, weight: float = 0.0):
        if node.id() == self.__id or self.connected_to(node):
            pass

        self.__edges.append(Edge(self, node, weight, direction))

    def __str__(self) -> str:
        return f"Node: (#{self.__id}, value={self.__value}, {len(self.__edges)} connections)"


class Edge:
    __source: Node
    __dest: Node
    __weight: float
    __direction: Edge_Direction

    def __init__(
        self,
        n1: Node,
        n2: Node,
        weight: float,
        direction: Edge_Direction,
    ) -> None:
        self.__source = n2 if direction == "left" else n1
        self.__dest = n1 if direction == "left" else n2
        self.__weight = weight
        self.__direction = direction

        self.__source.add(self)
        self.__dest.add(self)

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

    def __str__(self) -> str:
        return f"({self.__source.id()})---{'<' if self.__direction == 'left' else '>'}---({self.__dest.id()})"


class Graph:
    __nodes: list[Node]
    __edges: list[Edge]

    def __init__(self) -> None:
        self.__nodes = []
        self.__edges = []

    def nodes(self):
        return self.__nodes

    def edges(self):
        return self.__edges

    def add_nodes(self, *nodes: Node):
        self.__nodes.extend(nodes)

    def add_edges(self, *edges: Edge):
        self.__edges.extend(edges)
