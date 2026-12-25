from tkinter import Canvas, Event

from src.core.graph import Graph
from src.gui.events.node_focus import set_node_focus
from src.gui.utils.helpers import (
    get_connector_index,
    get_connector_position,
    get_element_identifiers,
    update_connected_edges,
)
from src.gui.utils.state import WidgetState
from src.gui.utils.style import RenderStyle


def on_mouse_press_node(
    e: Event, canvas: Canvas, widget_state: WidgetState, style: type[RenderStyle]
):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        widget_state.focused_item = set_node_focus(
            canvas,
            widget_state.focused_item,
            None,
            "node-container",
            style.NODE_BORDER_COLOR.value,
            style.NODE_BORDER_COLOR_SELECTED.value,
        )
        return

    tags = canvas.gettags(item)
    node_tag = get_element_identifiers(canvas, item, "node")[0]

    if len(node_tag) == 0:
        widget_state.focused_item = set_node_focus(
            canvas,
            widget_state.focused_item,
            None,
            "node-container",
            style.NODE_BORDER_COLOR.value,
            style.NODE_BORDER_COLOR_SELECTED.value,
        )
        return

    node_id = node_tag.removeprefix("node_id_")

    if "node-edge-connector" in tags:
        position = get_connector_position(canvas, item)

        if position is None:
            return

        widget_state.focused_item = set_node_focus(
            canvas,
            widget_state.focused_item,
            None,
            "node-container",
            style.NODE_BORDER_COLOR.value,
            style.NODE_BORDER_COLOR_SELECTED.value,
        )

        widget_state.dragged_node_tag = None
        widget_state.last_mouse_position = None

        widget_state.edge_source_id = node_id
        widget_state.edge_source_connector = get_connector_index(canvas, item)

        if widget_state.edge_source_connector is None:
            widget_state.edge_source_id = None
            return

        widget_state.is_focused_on_edge = True

        canvas.coords(
            widget_state.line_id,
            position[0],
            position[1],
            e.x,
            e.y,
        )

        canvas.itemconfig(widget_state.line_id, state="normal")
        canvas.tag_raise(widget_state.line_id)

        return

    if "node-container" not in tags and "node-label" not in tags:
        return

    tag = next(
        (
            item_id
            for item_id in canvas.find_withtag(node_tag)
            if "node-container" in canvas.gettags(item_id)
        ),
        None,
    )

    if tag is None:
        return

    widget_state.dragged_node_tag = node_tag
    widget_state.last_mouse_position = (e.x, e.y)

    widget_state.focused_item = set_node_focus(
        canvas,
        widget_state.focused_item,
        tag,
        "node-container",
        style.NODE_BORDER_COLOR.value,
        style.NODE_BORDER_COLOR_SELECTED.value,
    )


def on_mouse_motion_node(
    e: Event, canvas: Canvas, widget_state: WidgetState, graph: Graph
):
    if widget_state.is_focused_on_edge:
        coords = canvas.coords(widget_state.line_id)

        if len(coords) == 4:
            canvas.coords(
                widget_state.line_id,
                coords[0],
                coords[1],
                e.x,
                e.y,
            )

        return

    if (
        widget_state.dragged_node_tag is None
        or widget_state.last_mouse_position is None
    ):
        return

    previous_x, previous_y = widget_state.last_mouse_position

    dx = e.x - previous_x
    dy = e.y - previous_y

    if dx == 0 and dy == 0:
        return

    canvas.move(widget_state.dragged_node_tag, dx, dy)  # pyright: ignore[reportUnknownMemberType]

    node_id = widget_state.dragged_node_tag.removeprefix("node_id_")

    x0, y0 = widget_state.node_positions[node_id]
    widget_state.node_positions[node_id] = (x0 + dx, y0 + dy)

    update_connected_edges(
        canvas,
        graph,
        node_id,
        widget_state.edge_connectors,
        widget_state.edge_items,
        widget_state.direction_items,
    )

    widget_state.last_mouse_position = (e.x, e.y)


def on_mouse_release_node(
    e: Event,
    canvas: Canvas,
    widget_state: WidgetState,
    graph: Graph,
):

    if widget_state.is_focused_on_edge:
        target_id: str | None = None
        target_connector: int | None = None
        area = 5

        overlapping = canvas.find_overlapping(
            e.x - area,
            e.y - area,
            e.x + area,
            e.y + area,
        )

        for item in reversed(overlapping):
            tags = canvas.gettags(item)

            if "node-edge-connector" not in tags:
                continue

            candidate_id = get_element_identifiers(canvas, item, "node")[1]

            if len(candidate_id) == 0 or candidate_id == widget_state.edge_source_id:
                continue

            connector_index = get_connector_index(canvas, item)

            if connector_index is None:
                continue

            target_id = candidate_id
            target_connector = connector_index
            break

        if (
            widget_state.edge_source_id is not None
            and widget_state.edge_source_connector is not None
            and target_id is not None
            and target_connector is not None
        ):
            source = graph.get_node(widget_state.edge_source_id)
            dest = graph.get_node(target_id)

            if source is not None and dest is not None:
                edge = graph.connect_nodes(source, dest)

                if edge:
                    widget_state.edge_connectors[edge.get_id()] = (
                        widget_state.edge_source_connector,
                        target_connector,
                    )

                    graph.add_edge(edge)

        canvas.coords(widget_state.line_id, 0, 0, 0, 0)
        canvas.itemconfig(widget_state.line_id, state="hidden")

        widget_state.edge_source_id = None
        widget_state.edge_source_connector = None
        widget_state.is_focused_on_edge = False

    widget_state.dragged_node_tag = None
    widget_state.last_mouse_position = None
