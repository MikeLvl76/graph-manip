__all__ = ["render_graph_menu"]


from random import randint, uniform
from tkinter import Misc, simpledialog, ttk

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
    infos = ""

    nodes = g.get_nodes()
    edges = g.get_edges()

    infos += f"{len(nodes)} nodes\n"
    infos += f"{len(edges)} edges\n"

    infos += (
        f"Min degree (In): {min((g.get_degree('in', n) for n in nodes), default=0)}\n"
    )
    infos += (
        f"Max degree (In): {max((g.get_degree('in', n) for n in nodes), default=0)}\n"
    )

    infos += (
        f"Min degree (Out): {min((g.get_degree('out', n) for n in nodes), default=0)}\n"
    )
    infos += (
        f"Max degree (Out): {max((g.get_degree('out', n) for n in nodes), default=0)}\n"
    )

    infos += f"Min degree (Total): {min((g.get_degree('both', n) for n in nodes), default=0)}\n"
    infos += f"Max degree (Total): {max((g.get_degree('both', n) for n in nodes), default=0)}\n"

    infos += f"Max weight: {max((e.get_weight() for e in edges), default=0.0)}"

    return infos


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
    )

    if not form:
        return g

    node_count = form.get("node_count")
    enable_connection = form.get("enable_connection")
    random_weight = form.get("random_weight")

    if not node_count or enable_connection is None:
        return g

    for i in range(node_count):
        g.add_node(Node(f"Node {i + 1}"))

    if enable_connection:
        nodes = list(g.get_nodes())

        if len(nodes) > 1:
            for i, node in enumerate(nodes):
                next_node = nodes[(i + 1) % len(nodes)]

                edge = g.connect_nodes(node, next_node)

                if edge is not None:
                    if random_weight:
                        edge.set_weight(round(uniform(1.0, 10.0), 3))
                    g.add_edge(edge)

    return g


def generate_random(
    node_range: tuple[int, int] = (1, 5),
    connections_range: tuple[int, int] = (1, 3),
    weight_range: tuple[float, float] = (1.0, 10.0),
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

        edge = g.connect_nodes(n1, n2)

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
            lambda: graph.extend(generate_random((10, 20), (5, 15), (10.0, 50.0))),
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
