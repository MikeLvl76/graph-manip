from __future__ import annotations

from typing import Any, Required, TypedDict, Unpack

from src.core.abstract.abstract_element import AbstractElement

__all__ = ["AbstractNode"]

NodeAttributes = TypedDict(
    "NodeAttributes", {"edges": Required[set[str]]}, extra_items=Any
)


class AbstractNode(AbstractElement):
    def __init__(
        self, label: str | None = None, **kwargs: Unpack[NodeAttributes]
    ) -> None:
        if "edges" not in kwargs:
            kwargs["edges"] = ()

        super().__init__(label, **kwargs)

    def get_edges(self) -> set[str]:
        return self._attributes["edges"]

    def add_edges(self, *ids: str) -> None:
        edges: set[str] = {*self._attributes["edges"], *ids}
        self._attributes.update({"edges": edges})

    def remove_edge(self, id: str) -> None:
        edges: set[str] = {*self._attributes["edges"]}
        edges.remove(id)
        self._attributes.update({"edges": edges})
