from tkinter import Canvas, Event, Misc, simpledialog

from src.core.graph import Graph
from src.gui.ui.context_menu import add_context_menu
from src.gui.utils.helpers import get_element_identifiers


def copy_node(graph: Graph, id: str):
    node = graph.get_node(id)

    if node is None:
        return

    copied = graph.copy_node(node)
    graph.add_node(copied)


def rename_node(parent: Misc, graph: Graph, id: str):
    node = graph.get_node(id)

    if not node:
        return

    result = simpledialog.askstring(
        "Rename label", "Enter new label:", initialvalue=node.get_label(), parent=parent
    )

    if result:
        graph.update_node(id, label=result)


def remove_node(graph: Graph, id: str):
    graph.remove_node(graph.get_node(id))


def open_node_menu(e: Event, canvas: Canvas, graph: Graph):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    node_id = get_element_identifiers(canvas, item, "node")[1]
    if not node_id:
        return

    add_context_menu(
        canvas,
        ("Copy", lambda: copy_node(graph, node_id)),
        ("Rename", lambda: rename_node(canvas, graph, node_id)),
        ("Remove", lambda: remove_node(graph, node_id)),
    ).tk_popup(e.x_root, e.y_root)
