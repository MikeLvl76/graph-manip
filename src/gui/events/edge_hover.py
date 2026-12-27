from tkinter import Canvas, Event

from src.core.graph import Graph
from src.gui.utils.helpers import get_element_identifiers
from src.gui.utils.tooltip import Tooltip


def on_edge_enter(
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

    edge_id = get_element_identifiers(canvas, item, "edge")[1]
    edge = graph.get_edge(edge_id)

    if edge:
        tooltip.set_head(f"Edge #{edge_id}")

        label = f"{edge.get_label() if edge.get_label() is not None else 'No label'}"
        direction = f"{'Directed' if edge.is_directed() else 'Non-directed'}"
        weight = f"Weight: {edge.get_weight()}"
        source = f"Node (Source): {edge.get_source_id()}"
        dest = f"Node (Dest): {edge.get_dest_id()}"

        tooltip.set_content(f"{label}\n{direction}\n{weight}\n{source}\n{dest}")

    tooltip.show(e)


def on_edge_leave(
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
