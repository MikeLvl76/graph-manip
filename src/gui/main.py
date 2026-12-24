from random import randint
from tkinter import (
    Canvas,
    Event,
    Tk,
    simpledialog,
)

from src.core.edge import Edge
from src.core.graph import Graph
from src.core.graph_observer import GraphEvent
from src.core.node import Node
from src.gui.events.node_drag import (
    on_mouse_motion_node,
    on_mouse_press_node,
    on_mouse_release_node,
)
from src.gui.events.node_hover import on_node_enter, on_node_leave
from src.gui.render.context_menu import render_menu
from src.gui.render.toolbar import render_toolbar
from src.gui.tooltip import Tooltip
from src.gui.utils.helpers import (
    RenderStyle,
    WidgetState,
    compute_triangle_position,
    get_element_identifiers,
    get_node_connector_position,
)

root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)

root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")
root.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]


canvas = Canvas(
    root,
    bg=RenderStyle.CANVAS_BG_COLOR.value,
    width=SCREEN_WIDTH,
    height=SCREEN_HEIGHT,
)
canvas.pack()

graph = Graph()
tooltip = Tooltip(root)


# Toolbar
operations = [
    ("add", lambda: graph.add_node(Node("Default node"))),
    ("remove", lambda: graph.remove_node(graph.get_last_node())),
    ("clear", lambda: graph.clear()),
]

## Need to assign value to make images persist
images = render_toolbar(canvas, operations)


# Widget state handler
widget_state = WidgetState()
widget_state.line_id = canvas.create_line(
    0,
    0,
    0,
    0,
    fill=RenderStyle.LINE_DRAWING_COLOR.value,
    state="hidden",
    width=3,
)


# Rendering Graph
def render_node(node: Node):
    node_id = node.get_id()
    node_tag = f"node_id_{node_id}"

    if node_id not in widget_state.node_positions:
        max_x = max(50, SCREEN_WIDTH - RenderStyle.NODE_WIDTH.value - 50)
        max_y = max(50, SCREEN_HEIGHT - RenderStyle.NODE_HEIGHT.value - 50)

        widget_state.node_positions[node_id] = (
            randint(50, max_x),
            randint(50, max_y),
        )

    x0, y0 = widget_state.node_positions[node_id]

    width = RenderStyle.NODE_WIDTH.value
    height = RenderStyle.NODE_HEIGHT.value
    radius = RenderStyle.NODE_RADIUS.value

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
        outline=RenderStyle.NODE_BORDER_COLOR.value,
        fill=RenderStyle.NODE_BG_COLOR.value,
        tags=("graph", "node", node_tag, "node-container"),
        smooth=True,
        splinesteps=128,
    )

    label = node.get_label()

    canvas.create_text(
        x0 + width / 2,
        y0 + height / 2,
        text=label if label is not None else "",
        fill=RenderStyle.NODE_TEXT_COLOR.value,
        tags=("graph", "node", node_tag, "node-label"),
    )

    canvas.create_oval(
        x0 + width / 2 - RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        y0 - RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        x0 + width / 2 + RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        y0 + RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        fill=RenderStyle.EDGE_CONNECTOR_BG_COLOR.value,
        outline="#000000",
        tags=("graph", node_tag, "node-edge-connector", "connector-0"),
    )

    canvas.create_oval(
        x0 + width / 2 - RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        y0 + height - RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        x0 + width / 2 + RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        y0 + height + RenderStyle.EDGE_CONNECTOR_RADIUS.value,
        fill=RenderStyle.EDGE_CONNECTOR_BG_COLOR.value,
        outline="#000000",
        tags=("graph", node_tag, "node-edge-connector", "connector-1"),
    )


def render_edge(edge: Edge):
    source_id = edge.get_source_id()
    dest_id = edge.get_dest_id()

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


def render(event: GraphEvent | None = None):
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
        render_node(node)

    for edge in edges:
        render_edge(edge)

    canvas.tag_lower("edge")
    canvas.tag_lower("background")


graph.add_observer(render)


# Context Menu


def copy_node():
    node = graph.get_node(context_menu_node_id)

    if node is None:
        return

    copied = graph.copy_node(node)
    graph.add_node(copied)


def rename_node():
    node = graph.get_node(context_menu_node_id)

    if not node:
        return

    result = simpledialog.askstring(
        "Rename label",
        "Enter new label:",
        initialvalue=node.get_label(),
        parent=root,
    )

    if result:
        graph.rename_node(context_menu_node_id, result)


def remove_node():
    graph.remove_node(graph.get_node(context_menu_node_id))


node_context_menu = render_menu(
    canvas, ("Copy", copy_node), ("Rename", rename_node), ("Remove", remove_node)
)


def open_node_menu(e: Event):
    global context_menu_node_id

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    context_menu_node_id = get_element_identifiers(canvas, item, "node")[1]
    if len(context_menu_node_id) == 0:
        return

    node_context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("graph", "<Button-3>", open_node_menu)


def remove_edge():
    graph.remove_edge(graph.get_edge(context_menu_edge_id))


edge_context_menu = render_menu(canvas, ("Remove", remove_edge))


def open_edge_menu(e: Event):
    global context_menu_edge_id

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    context_menu_edge_id = get_element_identifiers(canvas, item, "edge")[1]
    if len(context_menu_edge_id) == 0:
        return

    edge_context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("edge", "<Button-3>", open_edge_menu)

# Node hover event
canvas.tag_bind(
    "node",
    "<Enter>",
    lambda e: on_node_enter(
        e,
        canvas,
        tooltip,
        graph,
        ("node-edge-connector", RenderStyle.NODE_BORDER_COLOR_SELECTED.value),
        ("node-label", RenderStyle.NODE_TEXT_COLOR_HOVER.value),
        ("node-container", RenderStyle.NODE_BG_COLOR_HOVER.value),
    ),
)
canvas.tag_bind(
    "node",
    "<Leave>",
    lambda e: on_node_leave(
        e,
        canvas,
        tooltip,
        ("node-edge-connector", RenderStyle.EDGE_CONNECTOR_BG_COLOR.value),
        ("node-label", RenderStyle.NODE_TEXT_COLOR.value),
        ("node-container", RenderStyle.NODE_BG_COLOR.value),
    ),
)


# Node drag event
canvas.bind(
    "<ButtonPress-1>",
    lambda e: on_mouse_press_node(e, canvas, widget_state, RenderStyle),
)
canvas.bind(
    "<B1-Motion>",
    lambda e: on_mouse_motion_node(e, canvas, widget_state, graph),
)
canvas.bind(
    "<ButtonRelease-1>",
    lambda e: on_mouse_release_node(e, canvas, widget_state, graph),
)


def draw_background():
    spacing = 15
    major_spacing = 9

    width = SCREEN_WIDTH
    height = SCREEN_HEIGHT

    start_x = int((width % spacing) / 2)
    start_y = int((height % spacing) / 2)

    for i, x in enumerate(range(start_x, width + spacing * 2, spacing)):
        for j, y in enumerate(range(start_y, height + spacing * 2, spacing)):
            is_major = i % major_spacing == 0 or j % major_spacing == 0

            radius = 3 if is_major else 2

            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="#4B4949" if is_major else "#505050",
                tags=("background", f"point_{i}_{j}"),
            )


draw_background()
render()

root.bind("<Destroy>", tooltip.cleanup)
root.mainloop()
