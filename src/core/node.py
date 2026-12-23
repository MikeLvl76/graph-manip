from __future__ import annotations

from typing import Any

from src.core.element import Element


class Node(Element):
    __value: Any | None

    def __init__(self, value: Any | None = None) -> None:
        super().__init__()
        self._label = f"Node #{self._id}"
        self.__value = value
        self._identifier = "Node"

    def get_value(self) -> None:
        return self.__value

    def set_value(self, value: Any) -> None:
        self.__value = value

    def contains(self, element: Element | None) -> bool:
        return (
            element is not None
            and element._identifier == "Edge"
            and element in self._elements
        )

    def add_element(self, element: Element) -> None:
        if not element or element._identifier != "Edge" or element in self._elements:
            return

        self._elements.append(element)

    def get_next_element(self, element: Element) -> Element | None:
        if not self.contains(element):
            return None

        return self._elements[self._elements.index(element) + 1]

    def remove_element(self, element: Element) -> None:
        if not self.contains(element):
            return

        self._elements.remove(element)

    def clear_elements(self) -> None:
        self._elements.clear()

    def copy(self) -> Node:
        node = Node(self.__value)
        node._elements = self._elements[:]

        for edge in node._elements:
            if edge.contains(self):
                edge.replace_element(self, node)

        return node

    def __str__(self) -> str:
        return f"Node: (#{self._id}, name={self._label}, {len(self._elements)} connection(s))"
