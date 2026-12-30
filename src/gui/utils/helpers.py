import math
from tkinter import Canvas
from typing import Literal

from src.core.graph import Graph
from src.gui.utils.state import WidgetState


def get_element_identifiers(
    canvas: Canvas, item: int, element_kind: Literal["node", "edge"]
) -> tuple[str, str]:
    tags = canvas.gettags(item)

    tag = next(
        (tag for tag in tags if tag.startswith(f"{element_kind}_id_")),
        None,
    )

    if not tag:
        return ("", "")

    id = tag.removeprefix(f"{element_kind}_id_")

    return (tag, id)


def get_connector_position(canvas: Canvas, item: int) -> tuple[float, float] | None:
    x0, y0, x1, y1 = canvas.bbox(item)

    return ((x0 + x1) / 2, (y0 + y1) / 2)


def get_node_connector_position(
    canvas: Canvas,
    node_id: str,
    connector_index: int,
) -> tuple[float, float] | None:
    node_tag = f"node_id_{node_id}"
    connector_tag = f"connector-{connector_index}"

    for item in canvas.find_withtag(node_tag):
        tags = canvas.gettags(item)

        if "node-edge-connector" in tags and connector_tag in tags:
            return get_connector_position(canvas, item)

    return None


def get_connector_index(canvas: Canvas, item: int) -> int | None:

    for tag in canvas.gettags(item):
        if tag.startswith("connector-"):
            try:
                return int(tag.removeprefix("connector-"))
            except ValueError:
                return None

    return None


def compute_middle_position(
    x1: float, y1: float, x2: float, y2: float, offset: float = 0.0
) -> tuple[float, float]:
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2

    angle = math.atan2(y2 - y1, x2 - x1)

    perp_x = math.cos(angle + math.pi / 2) + offset
    perp_y = math.sin(angle + math.pi / 2) + offset

    return (mid_x + math.cos(angle) + perp_x, mid_y + math.sin(angle) + perp_y)


def compute_triangle_position(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    size: float = 18,
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2

    angle = math.atan2(y2 - y1, x2 - x1)

    perp_x = math.cos(angle + math.pi / 2)
    perp_y = math.sin(angle + math.pi / 2)

    return (
        (
            mid_x + math.cos(angle) * size,
            mid_y + math.sin(angle) * size,
        ),
        (
            mid_x - math.cos(angle) * size / 2 + perp_x * size / 2,
            mid_y - math.sin(angle) * size / 2 + perp_y * size / 2,
        ),
        (
            mid_x - math.cos(angle) * size / 2 - perp_x * size / 2,
            mid_y - math.sin(angle) * size / 2 - perp_y * size / 2,
        ),
    )


def update_connected_edges(
    canvas: Canvas,
    graph: Graph,
    node_id: str,
    widget_state: WidgetState,
):
    for edge in graph.get_edges():
        source_id = edge.get_endpoint("source")
        dest_id = edge.get_endpoint("dest")

        if node_id not in (source_id, dest_id):
            continue

        source_connector, dest_connector = widget_state.edge_connectors.get(
            edge.get_id(),
            (0, 0),
        )

        source = get_node_connector_position(canvas, source_id, source_connector)
        dest = get_node_connector_position(canvas, dest_id, dest_connector)

        if source is None or dest is None:
            continue

        item = widget_state.edge_items.get(edge.get_id())

        if item is not None:
            canvas.coords(item, *source, *dest)

        label = widget_state.weight_label_items.get(edge.get_id())

        if label is not None:
            pos = compute_middle_position(*source, *dest, 18.0)
            canvas.coords(label, *pos)

        triangle = widget_state.direction_items.get(edge.get_id())

        if triangle is not None:
            if not edge.is_directed():
                del widget_state.direction_items[edge.get_id()]
                canvas.delete(triangle)
            a, b, c = compute_triangle_position(*source, *dest)
            canvas.coords(triangle, *a, *b, *c)
