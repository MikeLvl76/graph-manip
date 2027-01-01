from random import randint
from tkinter import Canvas

from src.core.edge import Edge
from src.core.graph import Graph
from src.core.graph_observer import GraphEvent
from src.core.node import Node
from src.gui.utils.helpers import (
    compute_middle_position,
    compute_triangle_position,
    get_node_connector_position,
)
from src.gui.utils.state import WidgetState
from src.gui.utils.style import RenderStyle

__all__ = ["render_graph"]


def render_node(
    canvas: Canvas,
    screen: tuple[int, int],
    node: Node,
    widget_state: WidgetState,
    style: type[RenderStyle],
):
    node_id = node.get_id()
    node_tag = f"node_id_{node_id}"

    if node_id not in widget_state.node_positions:
        screen_w, screen_h = screen
        max_x = max(50, screen_w - style.NODE_WIDTH.value - 50)
        max_y = max(50, screen_h - style.NODE_HEIGHT.value - 50)

        widget_state.node_positions[node_id] = (
            randint(50, max_x),
            randint(50, max_y),
        )

    x0, y0 = widget_state.node_positions[node_id]

    width = style.NODE_WIDTH.value
    height = style.NODE_HEIGHT.value
    radius = style.NODE_RADIUS.value

    points = [
        x0,
        y0,
        x0 + radius,
        y0,
        x0 + (width - radius),
        y0,
        x0 + width,
        y0,
        x0 + width,
        y0 + radius,
        x0 + width,
        y0 + (height - radius),
        x0 + width,
        y0 + height,
        x0 + (width - radius),
        y0 + height,
        x0 + radius,
        y0 + height,
        x0,
        y0 + height,
        x0,
        y0 + (height - radius),
        x0,
        y0 + radius,
        x0,
        y0,
    ]

    canvas.create_polygon(
        points,
        outline=style.NODE_BORDER_COLOR.value,
        fill=style.NODE_BG_COLOR.value,
        tags=("graph", "node", node_tag, "node-container"),
        smooth=True,
        splinesteps=128,
    )

    canvas.create_text(
        x0 + width / 2,
        y0 + 10,
        text=f"#{node.get_id()}",
        fill=style.NODE_TEXT_COLOR.value,
        tags=("graph", "node", node_tag, "node-id-label"),
    )

    # Separator
    canvas.create_line(
        x0 + 10,
        y0 + 20,
        x0 + width - 10,
        y0 + 20,
        fill=RenderStyle.NODE_BORDER_COLOR.value,
        width=1,
        smooth=True,
        tags=("graph", "node", node_tag, "node-separator"),
    )

    label = node.get_label()

    canvas.create_text(
        x0 + width / 2,
        y0 + height / 2,
        text=label if label is not None else "",
        fill=style.NODE_TEXT_COLOR.value,
        tags=("graph", "node", node_tag, "node-label"),
    )

    canvas.create_oval(
        x0 + width / 2 - style.EDGE_CONNECTOR_RADIUS.value,
        y0 - style.EDGE_CONNECTOR_RADIUS.value,
        x0 + width / 2 + style.EDGE_CONNECTOR_RADIUS.value,
        y0 + style.EDGE_CONNECTOR_RADIUS.value,
        fill=style.EDGE_CONNECTOR_BG_COLOR.value,
        outline="#000000",
        tags=("graph", node_tag, "node-edge-connector", "connector-0"),
    )

    canvas.create_oval(
        x0 + width / 2 - style.EDGE_CONNECTOR_RADIUS.value,
        y0 + height - style.EDGE_CONNECTOR_RADIUS.value,
        x0 + width / 2 + style.EDGE_CONNECTOR_RADIUS.value,
        y0 + height + style.EDGE_CONNECTOR_RADIUS.value,
        fill=style.EDGE_CONNECTOR_BG_COLOR.value,
        outline="#000000",
        tags=("graph", node_tag, "node-edge-connector", "connector-1"),
    )


def render_edge(canvas: Canvas, edge: Edge, widget_state: WidgetState):
    source_id = edge.get_endpoint("source")
    dest_id = edge.get_endpoint("dest")

    source_connector, dest_connector = widget_state.edge_connectors.get(
        edge.get_id(),
        (0, 0),
    )

    source = get_node_connector_position(canvas, source_id, source_connector)
    dest = get_node_connector_position(canvas, dest_id, dest_connector)

    if source is None or dest is None:
        return

    item = canvas.create_line(
        *source,
        *dest,
        fill=RenderStyle.EDGE_CONNECTOR_BG_COLOR.value,
        width=3,
        tags=("graph", "edge", f"edge_id_{edge.get_id()}"),
    )

    pos = compute_middle_position(*source, *dest, 18.0)
    label = canvas.create_text(
        *pos,
        text=edge.get_weight(),
        tags=("graph", "edge", f"edge_id_{edge.get_id()}", "weight"),
        fill="#ffffff",
        font=("Arial", 10),
    )
    widget_state.weight_label_items[edge.get_id()] = label

    if edge.is_directed():
        points = compute_triangle_position(*source, *dest)
        triangle = canvas.create_polygon(
            points,
            fill="#3E5196",
            outline="#f3f0f0",
            tags=("graph", "edge", f"edge_id_{edge.get_id()}", "direction"),
        )
        widget_state.direction_items[edge.get_id()] = triangle

    widget_state.edge_items[edge.get_id()] = item


def render_graph(
    canvas: Canvas,
    screen: tuple[int, int],
    widget_state: WidgetState,
    graph: Graph,
    style: type[RenderStyle],
    event: GraphEvent | None = None,
):
    canvas.delete("graph")
    widget_state.edge_items.clear()
    widget_state.direction_items.clear()

    nodes = graph.get_nodes()
    edges = graph.get_edges()

    node_ids = {node.get_id() for node in nodes}
    edge_ids = {edge.get_id() for edge in edges}

    for node_id in list(widget_state.node_positions):
        if node_id not in node_ids:
            del widget_state.node_positions[node_id]

    for edge_id in list(widget_state.edge_connectors):
        if edge_id not in edge_ids:
            del widget_state.edge_connectors[edge_id]

    for node in nodes:
        render_node(canvas, screen, node, widget_state, style)

    for edge in edges:
        render_edge(canvas, edge, widget_state)

    canvas.tag_lower("edge")
    canvas.tag_lower("background")
