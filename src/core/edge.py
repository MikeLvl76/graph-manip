from typing import Any

from src.core.abstract.abstract_edge import AbstractEdge


class Edge(AbstractEdge):
    def __init__(self, label: str | None = None, **kwargs: Any) -> None:
        super().__init__(label, **kwargs)

    def __hash__(self) -> int:
        return hash(self._id)

    def __str__(self) -> str:
        source = f"({self._attributes['source']})"
        dest = f"({self._attributes['dest']})"

        return f"[{source} ========== {dest}]"
