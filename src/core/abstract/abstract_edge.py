from __future__ import annotations

from src.core.abstract.abstract_element import AbstractElement


class AbstractEdge(AbstractElement):
    _weight: float
    _directed: bool
    _source_id: str
    _dest_id: str

    def get_weight(self) -> float:
        return self._weight

    def is_directed(self) -> bool:
        return self._directed

    def get_source_id(self) -> str:
        return self._source_id

    def get_dest_id(self) -> str:
        return self._dest_id

    def set_weight(self, weight: float) -> None:
        self._weight = weight

    def update_status(self) -> None:
        self._directed = not self._directed

    def set_source_id(self, id: str) -> None:
        if id == self._source_id or id == self._dest_id:
            return

        self._source_id = id

    def set_dest_id(self, id: str) -> None:
        if id == self._source_id or id == self._dest_id:
            return

        self._dest_id = id

    def contains(self, id: str) -> bool:
        return self._source_id == id or self._dest_id == id

    def get_opposite(self, node_id: str) -> str | None:
        if node_id == self._source_id:
            return self._dest_id

        if node_id == self._dest_id:
            return self._source_id

        return None
