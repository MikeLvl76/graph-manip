from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Literal

from uuid_extensions import uuid7str


class Element(ABC):
    _id: str
    _label: str | None
    _elements: list[Element]
    _identifier: Literal["Node", "Edge"]

    def __init__(self) -> None:
        id = uuid7str()
        self._id = id[id.rindex("-") + 1 :]
        self._label = None
        self._elements = []

    def get_id(self) -> str:
        return self._id

    def get_label(self) -> str | None:
        return self._label

    def set_label(self, label: str) -> None:
        self._label = label

    def get_element(self, id: str) -> Element | None:
        return next((e for e in self._elements if e._id == id), None)

    def get_elements(self) -> list[Element]:
        return self._elements

    def replace_element(self, target: Element, element: Element) -> None:
        for i, el in enumerate(self._elements):
            if el == target:
                self._elements.insert(i, element)
                self._elements.remove(target)
                break

    def is_single(self) -> bool:
        return len(self._elements) == 0

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Element):
            return False

        return self._id == value.get_id()

    def __ne__(self, value: object) -> bool:
        if not isinstance(value, Element):
            return True

        return self._id != value.get_id()

    @abstractmethod
    def get_next_element(self, element: Element) -> Element | None:
        pass

    @abstractmethod
    def contains(self, element: Element | None) -> bool:
        pass

    @abstractmethod
    def add_element(self, element: Element) -> None:
        pass

    @abstractmethod
    def remove_element(self, element: Element) -> None:
        pass
