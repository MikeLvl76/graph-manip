import math
from dataclasses import dataclass
from enum import Enum
from tkinter import Canvas
from typing import ClassVar, Literal

from src.core.graph import Graph


@dataclass
class WidgetState:
    line_id: int = -1
    focused_item: int | None = None
    context_menu_node_id: str | None = None
    context_menu_edge_id: str | None = None

    node_positions: ClassVar[dict[str, tuple[float, float]]] = {}
    edge_items: ClassVar[dict[str, int]] = {}
    direction_items: ClassVar[dict[str, int]] = {}

    dragged_node_tag: str | None = None
    last_mouse_position: tuple[int, int] | None = None

    edge_connectors: ClassVar[dict[str, tuple[int, int]]] = {}
    edge_source_connector: int | None = None
    edge_source_id: str | None = None
    is_focused_on_edge = False


RenderStyle = Enum(
    "RenderStyle",
    [
        ("CANVAS_BG_COLOR", "#000000"),
        ("NODE_BG_COLOR", "#131313"),
        ("NODE_BG_COLOR_HOVER", "#343435"),
        ("NODE_BORDER_COLOR", "#e9e4e4"),
        ("NODE_BORDER_COLOR_SELECTED", "#1C7905"),
        ("NODE_TEXT_COLOR", "#f0ebeb"),
        ("NODE_TEXT_COLOR_HOVER", "#838282"),
        ("NODE_WIDTH", 150),
        ("NODE_HEIGHT", 50),
        ("NODE_RADIUS", 30),
        ("EDGE_CONNECTOR_RADIUS", 5),
        ("LINE_DRAWING_COLOR", "#1cd21c"),
        ("EDGE_CONNECTOR_BG_COLOR", "#e8e7e7"),
    ],
)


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
    connectors: dict[str, tuple[int, int]],
    edge_items: dict[str, int],
    direction_items: dict[str, int],
):
    for edge in graph.get_edges():
        source_id = edge.get_source_id()
        dest_id = edge.get_dest_id()

        if node_id not in (source_id, dest_id):
            continue

        source_connector, dest_connector = connectors.get(
            edge.get_id(),
            (0, 0),
        )

        source = get_node_connector_position(canvas, source_id, source_connector)
        dest = get_node_connector_position(canvas, dest_id, dest_connector)

        if source is None or dest is None:
            continue

        item = edge_items.get(edge.get_id())

        if item is not None:
            canvas.coords(item, *source, *dest)

        triangle = direction_items.get(edge.get_id())

        if triangle is not None:
            a, b, c = compute_triangle_position(*source, *dest)
            canvas.coords(triangle, *a, *b, *c)
