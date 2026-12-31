__all__ = ["render_graph_menu"]


from random import randint, random, uniform
from tkinter import Misc, simpledialog, ttk
from typing import Literal

from src.core.graph import Graph
from src.core.node import Node
from src.gui.ui.askform import FormField, ask_form
from src.gui.ui.askpick import ask_multiple_pick_value, ask_pick_value
from src.gui.ui.modal import modal
from src.gui.ui.toolbar import add_menu, add_sub_menu


def add_node(root: Misc, graph: Graph):
    label = simpledialog.askstring(
        parent=root, title="Add Node", prompt="Type label", initialvalue="Node"
    )

    if not label:
        return

    graph.add_node(Node(label))


def remove_node(root: Misc, graph: Graph):
    id = ask_pick_value(
        root,
        "Remove Node",
        "Pick id to remove matching node",
        [n.get_id() for n in graph.get_nodes()],
    )

    if not id:
        return

    graph.remove_node_by_id(id)


def add_edge(root: Misc, graph: Graph):
    values = ask_multiple_pick_value(
        root,
        "Add Edge",
        ("Select source", [n.get_id() for n in graph.get_nodes()]),
        ("Select dest", [n.get_id() for n in graph.get_nodes()]),
    )

    if len(values) != 2:
        return

    (source, dest) = values

    if not source or not dest or source == dest:
        return

    edge = graph.connect_nodes_by_id(source, dest)

    if not edge:
        return

    graph.add_edge(edge)


def remove_edge(root: Misc, graph: Graph):
    id = ask_pick_value(
        root,
        "Remove Edge",
        "Pick id to remove matching edge",
        [e.get_id() for e in graph.get_edges()],
    )

    if not id:
        return

    graph.remove_edge_by_id(id)


def show_infos(g: Graph) -> str:
    nodes = g.get_nodes()
    edges = g.get_edges()

    extremums: dict[str, int] = {
        "in_degree_min": 0,
        "in_degree_max": 0,
        "out_degree_min": 0,
        "out_degree_max": 0,
        "total_degree_min": 0,
        "total_degree_max": 0,
    }

    for n in nodes:
        in_degree = g.get_degree("in", n)
        out_degree = g.get_degree("out", n)
        total_degree = g.get_degree("both", n)

        extremums["in_degree_min"] = min(extremums["in_degree_min"], in_degree)
        extremums["in_degree_max"] = max(extremums["in_degree_max"], in_degree)

        extremums["out_degree_min"] = min(extremums["out_degree_min"], out_degree)
        extremums["out_degree_max"] = max(extremums["out_degree_max"], out_degree)

        extremums["total_degree_min"] = min(extremums["total_degree_min"], total_degree)
        extremums["total_degree_max"] = max(extremums["total_degree_max"], total_degree)

    return "\n".join(
        (
            f"Node count: {len(nodes)}",
            f"Edge count: {len(edges)}",
            f"In degree (min): {extremums['in_degree_min']}",
            f"In degree (max): {extremums['in_degree_max']}",
            f"Out degree (min): {extremums['out_degree_min']}",
            f"Out degree (max): {extremums['out_degree_max']}",
            f"Total degree (min): {extremums['total_degree_min']}",
            f"Total degree (max): {extremums['total_degree_max']}",
            f"Max weight: {max((e.get_weight() for e in edges), default=0.0)}",
        )
    )


def generate(
    root: Misc,
) -> Graph:
    g = Graph()

    form = ask_form(
        root,
        "Generate new graph",
        FormField("node_count", "Number of nodes", int, 0),
        FormField("enable_connection", "Connect nodes", bool, False),
        FormField("random_weight", "Set random weight", bool, False),
        FormField(
            "directed",
            "Directed edges",
            list,
            "none",
            ["None", "Few", "High", "All"],
        ),
    )

    if not form:
        return g

    node_count = form.get("node_count")
    enable_connection = form.get("enable_connection")
    random_weight = form.get("random_weight")
    directed = form.get("directed")

    if not node_count or enable_connection is None:
        return g

    for i in range(node_count):
        g.add_node(Node(f"Node {i + 1}"))

    if enable_connection:
        nodes = list(g.get_nodes())

        if len(nodes) > 1:
            for i, node in enumerate(nodes):
                next_node = nodes[(i + 1) % len(nodes)]

                is_directed = False

                match directed:
                    case "All":
                        is_directed = True

                    case "Few":
                        is_directed = round(random(), 2) <= 0.3

                    case "High":
                        is_directed = round(random(), 2) > 0.3

                    case _:
                        is_directed = False

                edge = g.connect_nodes(node, next_node, is_directed)

                if edge is not None:
                    if random_weight:
                        edge.set_weight(round(uniform(1.0, 10.0), 3))
                    g.add_edge(edge)

    return g


def generate_random(
    node_range: tuple[int, int] = (1, 5),
    connections_range: tuple[int, int] = (1, 3),
    weight_range: tuple[float, float] = (1.0, 10.0),
    directed: Literal["none", "few", "high", "all"] = "none",
) -> Graph:
    g = Graph()

    count = randint(*node_range)

    for i in range(count):
        g.add_node(Node(f"Node {i + 1}"))

    nodes = list(g.get_nodes())
    connections = min(randint(*connections_range), len(nodes) - 1)

    while connections > 0:
        i = randint(0, len(nodes) - 1)
        j = randint(0, len(nodes) - 1)

        n1 = nodes[i]
        n2 = nodes[j]

        is_directed = False

        match directed:
            case "all":
                is_directed = True

            case "few":
                is_directed = round(random(), 2) <= 0.3

            case "high":
                is_directed = round(random(), 2) > 0.3

            case _:
                is_directed = False

        edge = g.connect_nodes(n1, n2, is_directed)

        if edge is not None:
            edge.set_weight(round(uniform(*weight_range), 3))
            g.add_edge(edge)

        connections -= 1

    return g


def render_graph_menu(root: Misc, toolbar: ttk.Frame, graph: Graph):
    graph_menu = add_menu(
        toolbar,
        "Graph",
    )

    add_sub_menu(
        graph_menu,
        "Generate",
        (
            "Custom",
            lambda: graph.extend(generate(root)),
        ),
        (
            "Random",
            lambda: graph.extend(
                generate_random((10, 20), (5, 15), (10.0, 50.0), "high")
            ),
        ),
    )

    add_sub_menu(
        graph_menu,
        "Node",
        ("Add", lambda: add_node(root, graph)),
        ("Remove", lambda: remove_node(root, graph)),
    )
    add_sub_menu(
        graph_menu,
        "Edge",
        ("Add", lambda: add_edge(root, graph)),
        ("Remove", lambda: remove_edge(root, graph)),
    )

    add_sub_menu(
        graph_menu,
        "More",
        ("Info", lambda: modal(root, "Infos", show_infos(graph))),
        ("Clear", graph.clear),
    )
