from __future__ import annotations

from typing import Any, Literal, Required, TypedDict, Unpack

from src.core.abstract.abstract_element import AbstractElement

__all__ = ["AbstractEdge"]

EdgeAttributes = TypedDict(
    "EdgeAttributes",
    {
        "source": Required[str],
        "dest": Required[str],
        "directed": bool,
        "weight": float,
    },
    extra_items=Any,
)


class AbstractEdge(AbstractElement):
    def __init__(
        self, label: str | None = None, **kwargs: Unpack[EdgeAttributes]
    ) -> None:
        if "weight" not in kwargs:
            kwargs["weight"] = 0.0

        if "directed" not in kwargs:
            kwargs["directed"] = False

        super().__init__(label, **kwargs)

    def get_weight(self) -> float:
        return self._attributes["weight"]

    def is_directed(self) -> bool:
        return self._attributes["directed"]

    def set_weight(self, weight: float) -> None:
        self._attributes["weight"] = weight

    def update_status(self) -> None:
        self._attributes["directed"] = not self._attributes["directed"]

    def get_endpoint(self, endpoint: Literal["source", "dest"]):
        return self._attributes[endpoint]

    def set_endpoint(self, endpoint: Literal["source", "dest"], id: str) -> None:
        if self.contains(id):
            return

        self._attributes[endpoint] = id

    def has_endpoint(self, endpoint: Literal["source", "dest"], id: str) -> bool:
        return self._attributes[endpoint] == id

    def contains(self, id: str) -> bool:
        return id in (self._attributes["source"], self._attributes["dest"])

    def get_opposite(self, node_id: str) -> str | None:
        if node_id == self._attributes["source"]:
            return self._attributes["dest"]

        if node_id == self._attributes["dest"]:
            return self._attributes["source"]

        return None
