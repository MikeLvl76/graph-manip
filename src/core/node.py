from __future__ import annotations

from typing import Any

from src.core.abstract.abstract_node import AbstractNode


class Node(AbstractNode):
    def __init__(self, label: str | None = None, value: Any | None = None) -> None:
        super().__init__()
        self._label = label
        self._value = value
        self._edges_id = set()

    def __hash__(self) -> int:
        return hash(self._id)

    def __str__(self) -> str:
        return f"Node[id={self._id}, name={self._label}, connections={len(self._edges_id)}]"
