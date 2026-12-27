from collections.abc import Callable
from typing import Literal

type GraphEvent = Literal[
    "graph_extended",
    "node_added",
    "node_updated",
    "node_removed",
    "edge_added",
    "edge_updated",
    "edge_removed",
    "cleared",
]
type Observer = Callable[[GraphEvent], None]


class GraphObserver:
    _observers: set[Observer]

    def add_observer(self, observer: Observer):
        self._observers.add(observer)

    def remove_observer(self, observer: Observer):
        self._observers.discard(observer)

    def _notify(self, event: GraphEvent):
        for observer in tuple(self._observers):
            observer(event)
