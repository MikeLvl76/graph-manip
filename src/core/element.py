from __future__ import annotations

from typing import Any, Literal

from uuid_extensions import uuid7str

type EdgeDirection = Literal["left", "right"]

from abc import ABC


class Element(ABC):
    _id: str
    _label: str | None

    def __init__(self) -> None:
        id = uuid7str()
        self._id = id[id.rindex("-") + 1 :]
        self._label = None

    def get_id(self) -> str:
        return self._id

    def get_label(self) -> str | None:
        return self._label

    def set_label(self, label: str) -> None:
        self._label = label

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Element):
            return False

        return self._id == value.get_id()

    def __ne__(self, value: object) -> bool:
        if not isinstance(value, Element):
            return True

        return self._id != value.get_id()


class Node(Element):
    __value: Any | None
    __edges: list[Edge]

    def __init__(self, value: Any | None = None) -> None:
        super().__init__()
        self._label = f"Node #{self._id}"
        self.__value = value
        self.__edges = []

    def get_value(self) -> None:
        return self.__value

    def is_single(self) -> bool:
        return len(self.__edges) == 0

    def add_edge(self, edge: Edge) -> None:
        if not edge or edge in self.__edges:
            return

        self.__edges.append(edge)

    def get_edge(self, index: int) -> Edge | None:
        return self.__edges[index]

    def get_edges(self) -> list[Edge]:
        return self.__edges

    def set_value(self, value: Any) -> None:
        self.__value = value

    def isolate(self) -> None:
        for edge in self.__edges:
            edge.remove_connection(self)

        self.__edges.clear()

    def __str__(self) -> str:
        return f"Node: (#{self._id}, name={self._label}, {len(self.__edges)} connection(s))"


class Edge(Element):
    __source: Node | None
    __dest: Node | None
    __weight: float
    __direction: EdgeDirection

    def __init__(
        self,
        n1: Node,
        n2: Node,
        direction: EdgeDirection,
        weight: float = 0,
    ) -> None:
        super().__init__()
        self.__source = n2 if direction == "left" else n1
        self.__dest = n1 if direction == "left" else n2
        self.__direction = direction
        self.__weight = weight

    def get_source(self) -> Node | None:
        return self.__source

    def get_dest(self) -> Node | None:
        return self.__dest

    def get_opposite_of(self, node: Node) -> Node | None:
        if not node:
            return None

        if self.__source == node:
            return self.__dest

        if self.__dest == node:
            return self.__source

        return None

    def get_weight(self) -> float:
        return self.__weight

    def get_direction(self) -> EdgeDirection:
        return self.__direction

    def set_source(self, node: Node) -> None:
        self.__source = node

    def set_dest(self, node: Node) -> None:
        self.__dest = node

    def set_weight(self, weight: float = 0.0) -> None:
        self.__weight = weight

    def set_direction(self, direction: EdgeDirection) -> None:
        self.__direction = direction

    def contains(self, node: Node) -> bool:
        if not node:
            return False

        return self.__source == node or self.__dest == node

    def remove_connection(self, node: Node) -> None:
        if not self.contains(node):
            return

        if self.__source == node:
            self.__source = None

        elif self.__dest == node:
            self.__dest = None

    def __str__(self) -> str:
        source = f"({self.__source._label})" if self.__source else "None"
        dest = f"({self.__dest._label})" if self.__dest else "None"
        direction = f"{'<<<' if self.__direction == 'left' else '>>>'}"

        return f"({source}) ===== {direction} ===== ({dest})"
