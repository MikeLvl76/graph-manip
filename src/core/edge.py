from typing import Literal

from src.core.element import Element

type EdgeDirection = Literal["left", "right"]


class Edge(Element):
    __weight: float
    __direction: EdgeDirection

    def __init__(
        self,
        n1: Element,
        n2: Element,
        direction: EdgeDirection,
        weight: float = 0,
    ) -> None:
        super().__init__()
        if n1._identifier != "Node" or n2._identifier != "Node":
            raise ValueError("elements identifier must be 'Node'")

        self._elements.extend([n1, n2] if direction == "left" else [n2, n1])
        self.__direction = direction
        self.__weight = weight
        self._identifier = "Edge"

    def get_weight(self) -> float:
        return self.__weight

    def get_direction(self) -> EdgeDirection:
        return self.__direction

    def set_source(self, node: Element) -> None:
        if len(self._elements) == 0:
            self.add_element(node)
            return

        self._elements[0] = node

    def set_dest(self, node: Element) -> None:
        if len(self._elements) == 0:
            self.add_element(node)
            return

        self._elements[1] = node

    def set_weight(self, weight: float = 0.0) -> None:
        self.__weight = weight

    def set_direction(self, direction: EdgeDirection) -> None:
        self.__direction = direction

    def contains(self, element: Element | None) -> bool:
        return (
            element is not None
            and element._identifier == "Node"
            and element in self._elements
        )

    def add_element(self, element: Element) -> None:
        if self.contains(element) or len(self._elements) > 2:
            return

        self._elements.append(element)

    def get_next_element(self, element: Element) -> Element | None:
        if not self.contains(element):
            return None

        if self._elements[0] == element:
            return self._elements[1]

        if self._elements[1] == element:
            return self._elements[0]

        return None

    def remove_element(self, element: Element) -> None:
        if not self.contains(element):
            return

        self._elements.clear()

    def __str__(self) -> str:
        n1, n2 = self._elements
        source = f"({n1._label})" if n1 else "None"
        dest = f"({n2._label})" if n2 else "None"
        direction = f"{'<<<' if self.__direction == 'left' else '>>>'}"

        return f"({source}) ===== {direction} ===== ({dest})"
