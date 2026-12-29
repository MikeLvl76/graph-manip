from tkinter import Canvas, Event, Misc, simpledialog

from src.core.graph import Graph
from src.gui.ui.context_menu import add_context_menu
from src.gui.utils.helpers import get_element_identifiers


def set_edge_label(parent: Misc, graph: Graph, id: str):
    edge = graph.get_edge(id)

    if not edge:
        return

    result = simpledialog.askstring(
        "Rename label",
        "Enter new label:",
        initialvalue=edge.get_label(),
        parent=parent,
    )

    if result:
        graph.update_edge(id, label=result)


def set_edge_weight(parent: Misc, graph: Graph, id: str):
    edge = graph.get_edge(id)

    if not edge:
        return

    result = simpledialog.askfloat(
        "Update weight",
        "Enter new weight:",
        initialvalue=edge.get_weight(),
        parent=parent,
    )

    if result:
        graph.update_edge(id, weight=result)


def toggle_edge_direction(graph: Graph, id: str):
    graph.update_edge(id, toggle_direction=True)


def remove_edge(graph: Graph, id: str):
    graph.remove_edge(graph.get_edge(id))


def open_edge_menu(e: Event, canvas: Canvas, graph: Graph):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    edge_id = get_element_identifiers(canvas, item, "edge")[1]
    if not edge_id:
        return

    add_context_menu(
        canvas,
        ("Rename", lambda: set_edge_label(canvas, graph, edge_id)),
        ("Update weight", lambda: set_edge_weight(canvas, graph, edge_id)),
        ("Toggle direction", lambda: toggle_edge_direction(graph, edge_id)),
        ("Remove", lambda: remove_edge(graph, edge_id)),
    ).tk_popup(e.x_root, e.y_root)
