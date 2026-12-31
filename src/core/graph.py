from __future__ import annotations

from typing import Any, Literal

from src.core.edge import Edge
from src.core.graph_observer import GraphObserver
from src.core.node import Node


class Graph(GraphObserver):
    __nodes: set[Node]
    __edges: set[Edge]

    def __init__(self) -> None:
        super().__init__()
        self.__nodes = set()
        self.__edges = set()
        self._observers = set()

    def get_node_index(self, node: Node) -> int | None:
        return list(self.__nodes).index(node)

    def get_node(self, id: str | None) -> Node | None:
        return next((n for n in self.__nodes if n.get_id() == id), None)

    def get_nodes(self) -> set[Node]:
        return self.__nodes

    def get_edge_index(self, edge: Edge) -> int | None:
        return list(self.__edges).index(edge)

    def get_edge(self, id: str | None) -> Edge | None:
        return next((e for e in self.__edges if e.get_id() == id), None)

    def get_edges(self) -> set[Edge]:
        return self.__edges

    def add_node(self, node: Node | None = None) -> None:
        self.__nodes.add(
            node
            if node is not None
            else Node(f"Node {len(self.__nodes) + 1}", edges=())
        )
        self._notify("node_added")

    def add_edge(self, edge: Edge) -> None:
        self.__edges.add(edge)
        self._notify("edge_added")

    def has_edge_between_ids(self, source: str, dest: str) -> bool:
        return any(e for e in self.__edges if e.contains(source) and e.contains(dest))

    def has_edge_between(self, source: Node, dest: Node) -> bool:
        return any(
            e
            for e in self.__edges
            if e.contains(source.get_id()) and e.contains(dest.get_id())
        )

    def connect_nodes_by_id(self, source: str, dest: str) -> Edge | None:
        if (
            source == dest
            or not source
            or not dest
            or self.has_edge_between_ids(source, dest)
        ):
            return

        s = self.get_node(source)
        d = self.get_node(dest)

        if not s or not d:
            return

        edge = Edge(None, source=source, dest=dest, directed=True, weight=0.0)

        s.add_edges(edge.get_id())
        d.add_edges(edge.get_id())

        self._notify("edge_added")
        return edge

    def connect_nodes(
        self, source: Node, dest: Node, directed: bool = False
    ) -> Edge | None:
        if (
            source == dest
            or not source
            or not dest
            or self.has_edge_between(source, dest)
        ):
            return

        edge = Edge(
            None,
            source=source.get_id(),
            dest=dest.get_id(),
            directed=directed,
            weight=0.0,
        )

        source.add_edges(edge.get_id())
        dest.add_edges(edge.get_id())

        self._notify("edge_added")
        return edge

    def remove_node_by_id(self, id: str | None) -> None:
        if not id:
            return

        self.remove_node(self.get_node(id))

    def remove_node(self, node: Node | None) -> None:
        if not node or node not in self.__nodes:
            return

        edges = list(node.get_edges())[:]
        for id in edges:
            node.remove_edge(id)

        self.__nodes.remove(node)
        self._notify("node_removed")

    def remove_edge_by_id(self, id: str | None) -> None:
        if not id:
            return

        self.remove_edge(self.get_edge(id))

    def remove_edge(self, edge: Edge | None) -> None:
        if not edge or edge not in self.__edges:
            return

        source = self.get_node(edge.get_endpoint("source"))
        dest = self.get_node(edge.get_endpoint("dest"))

        if not source or not dest:
            return

        source.remove_edge(edge.get_id())
        dest.remove_edge(edge.get_id())

        self.__edges.remove(edge)
        self._notify("edge_removed")

    def get_first_node(self) -> Node | None:
        return next(iter(self.__nodes))

    def get_last_node(self) -> Node | None:
        return list(self.__nodes)[-1]

    def update_node(self, id: str | None, **kwargs: Any) -> None:
        node = self.get_node(id)
        if not node:
            return

        label: str | None = kwargs.get("label")

        if label is not None:
            node.set_label(label)

        self._notify("node_updated")

    def update_edge(self, id: str | None, **kwargs: Any):
        edge = self.get_edge(id)
        if not edge:
            return

        label: str | None = kwargs.get("label")
        weight: float | None = kwargs.get("weight")
        toggle: bool | None = kwargs.get("toggle_direction")

        if label is not None:
            edge.set_label(label)

        if weight is not None:
            edge.set_weight(weight)

        if toggle is not None:
            edge.update_status()

        self._notify("edge_updated")

    def get_neighbors(self, node: Node) -> set[Node]:
        neighbors: set[Node] = set()

        for edge in self.__edges:
            if edge.contains(node.get_id()):
                opposite = edge.get_opposite(node.get_id())
                if opposite is not None:
                    found = self.get_node(opposite)
                    if found is not None:
                        neighbors.add(found)

        return neighbors

    def get_degree(self, which: Literal["in", "out", "both"], node: Node) -> int:
        if which == "both":
            return len(node.get_edges())

        degree = 0
        for id in node.get_edges():
            edge = self.get_edge(id)

            if not edge or not edge.is_directed():
                continue

            if edge.has_endpoint("dest" if which == "in" else "source", node.get_id()):
                degree += 1

        return degree

    def copy_node(self, node: Node) -> Node:
        new = Node(node.get_label(), **node.get_attributes())

        ids: list[str] = []

        for id in node.get_edges():
            edge = self.get_edge(id)

            if not edge:
                continue

            if edge.get_endpoint("source") == node.get_id():
                new_edge = Edge(source=new.get_id(), dest=edge.get_endpoint("dest"))
                self.add_edge(new_edge)
                ids.append(new_edge.get_id())

            elif edge.get_endpoint("dest") == node.get_id():
                new_edge = Edge(source=edge.get_endpoint("source"), dest=new.get_id())
                self.add_edge(new_edge)
                ids.append(new_edge.get_id())

        new.add_edges(*ids)
        self._notify("node_added")

        return new

    def extend(self, g: Graph | None) -> None:
        if not g or len(g.get_nodes()) == 0 or len(g.get_edges()) == 0:
            return

        self.__nodes.update(g.get_nodes())
        self.__edges.update(g.get_edges())
        self._notify("graph_extended")

    def clear(self) -> None:
        self.__nodes.clear()
        self.__edges.clear()

        self._notify("cleared")

    def __str__(self) -> str:
        node_count = f"{len(self.__nodes)}"
        edge_count = f"{len(self.__edges)}"

        return f"Graph[nodes={node_count}, edges={edge_count}]"
