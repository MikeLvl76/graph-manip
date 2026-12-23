from __future__ import annotations

from typing import Any

from src.core.abstract.abstract_element import AbstractElement


class AbstractNode(AbstractElement):
    _value: Any | None
    _edges_id: set[str]

    def get_value(self) -> Any | None:
        return self._value

    def set_value(self, value: Any) -> None:
        self._value = value

    def get_edges_id(self) -> set[str]:
        return self._edges_id

    def add_edges(self, *ids: str) -> None:
        self._edges_id.update(ids)

    def remove_edge(self, id: str) -> None:
        self._edges_id.remove(id)
