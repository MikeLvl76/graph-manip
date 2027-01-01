from tkinter import Canvas, Event

from src.core.graph import Graph
from src.gui.ui.tooltip import Tooltip
from src.gui.utils.helpers import get_element_identifiers


def on_node_enter(
    e: Event,
    canvas: Canvas,
    tooltip: Tooltip,
    graph: Graph,
    *matches: tuple[str, str],
):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    tags = canvas.gettags(item)

    for match in matches:
        tag, color = match

        if tag in tags:
            canvas.itemconfig(item, fill=color)

    node_id = get_element_identifiers(canvas, item, "node")[1]
    node = graph.get_node(node_id)

    if node:
        tooltip.set_head(f"Node #{node_id}")

        degree = (
            graph.get_degree("in", node),
            graph.get_degree("out", node),
            graph.get_degree("both", node),
        )

        text = f"Degree (In, Out, Total): {degree}\n"

        if len(node.get_edges()) > 0:
            for neighbor in graph.get_neighbors(node):
                text += f"Connected to node #{neighbor.get_id()}\n"

        tooltip.set_content(text)

    tooltip.show(e)


def on_node_leave(
    e: Event,
    canvas: Canvas,
    tooltip: Tooltip,
    *matches: tuple[str, str],
):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    tags = canvas.gettags(item)

    for match in matches:
        tag, color = match

        if tag in tags:
            canvas.itemconfig(item, fill=color)

    tooltip.hide(e)
