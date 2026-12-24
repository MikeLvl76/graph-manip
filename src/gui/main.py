import math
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
from src.gui.render.context_menu import render_menu
from src.gui.render.toolbar import render_toolbar
from src.gui.tooltip import Tooltip

CANVAS_BG_COLOR = "#000000"
NODE_BG_COLOR = "#131313"
NODE_BG_COLOR_HOVER = "#343435"
NODE_BORDER_COLOR = "#e9e4e4"
NODE_BORDER_COLOR_SELECTED = "#1C7905"
NODE_TEXT_COLOR = "#f0ebeb"
NODE_TEXT_COLOR_HOVER = "#838282"

NODE_WIDTH = 150
NODE_HEIGHT = 50
NODE_RADIUS = 30
EDGE_CONNECTOR_RADIUS = 5

LINE_DRAWING_COLOR = "#1cd21c"
EDGE_CONNECTOR_BG_COLOR = "#e8e7e7"

root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)

root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")
root.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

canvas = Canvas(
    root,
    bg=CANVAS_BG_COLOR,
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

## Need to assign value to persist images
images = render_toolbar(canvas, operations)


# Widget state handlers

focused_item: int | None = None
context_menu_node_id: str | None = None
context_menu_edge_id: str | None = None

node_positions: dict[str, tuple[float, float]] = {}
edge_items: dict[str, int] = {}
direction_items: dict[str, int] = {}

dragged_node_tag: str | None = None
last_mouse_position: tuple[int, int] | None = None

edge_connectors: dict[str, tuple[int, int]] = {}
edge_source_connector: int | None = None
edge_source_id: str | None = None
is_focused_on_edge = False

line_id = canvas.create_line(
    0,
    0,
    0,
    0,
    fill=LINE_DRAWING_COLOR,
    state="hidden",
    width=3,
)


# Utilities


def get_node_tag(item: int) -> str | None:
    tags = canvas.gettags(item)

    return next(
        (tag for tag in tags if tag.startswith("node_id_")),
        None,
    )


def get_node_id(item: int) -> str | None:
    node_tag = get_node_tag(item)

    if node_tag is None:
        return None

    return node_tag.removeprefix("node_id_")


def get_edge_tag(item: int) -> str | None:
    tags = canvas.gettags(item)

    return next(
        (tag for tag in tags if tag.startswith("edge_id_")),
        None,
    )


def get_edge_id(item: int) -> str | None:
    edge_tag = get_edge_tag(item)

    if edge_tag is None:
        return None

    return edge_tag.removeprefix("edge_id_")


def get_connector_position(item: int) -> tuple[float, float] | None:
    x0, y0, x1, y1 = canvas.bbox(item)

    return ((x0 + x1) / 2, (y0 + y1) / 2)


def get_node_connector_position(
    node_id: str,
    connector_index: int,
) -> tuple[float, float] | None:
    node_tag = f"node_id_{node_id}"
    connector_tag = f"connector-{connector_index}"

    for item in canvas.find_withtag(node_tag):
        tags = canvas.gettags(item)

        if "node-edge-connector" in tags and connector_tag in tags:
            return get_connector_position(item)

    return None


def get_connector_index(item: int) -> int | None:

    for tag in canvas.gettags(item):
        if tag.startswith("connector-"):
            try:
                return int(tag.removeprefix("connector-"))
            except ValueError:
                return None

    return None


def update_connected_edges(node_id: str):
    for edge in graph.get_edges():
        source_id = edge.get_source_id()
        dest_id = edge.get_dest_id()

        if node_id not in (source_id, dest_id):
            continue

        source_connector, dest_connector = edge_connectors.get(
            edge.get_id(),
            (0, 0),
        )

        source = get_node_connector_position(source_id, source_connector)
        dest = get_node_connector_position(dest_id, dest_connector)

        if source is None or dest is None:
            continue

        item = edge_items.get(edge.get_id())

        if item is not None:
            canvas.coords(item, *source, *dest)

        triangle = direction_items.get(edge.get_id())

        if triangle is not None:
            a, b, c = compute_triangle_position(*source, *dest)
            canvas.coords(triangle, *a, *b, *c)


# Rendering Graph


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


def render_node(node: Node):
    node_id = node.get_id()
    node_tag = f"node_id_{node_id}"

    if node_id not in node_positions:
        max_x = max(50, SCREEN_WIDTH - NODE_WIDTH - 50)
        max_y = max(50, SCREEN_HEIGHT - NODE_HEIGHT - 50)

        node_positions[node_id] = (
            randint(50, max_x),
            randint(50, max_y),
        )

    x0, y0 = node_positions[node_id]

    width = NODE_WIDTH
    height = NODE_HEIGHT
    radius = NODE_RADIUS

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
        outline=NODE_BORDER_COLOR,
        fill=NODE_BG_COLOR,
        tags=("graph", "node", node_tag, "node-container"),
        smooth=True,
        splinesteps=128,
    )

    label = node.get_label()

    canvas.create_text(
        x0 + width / 2,
        y0 + height / 2,
        text=label if label is not None else "",
        fill=NODE_TEXT_COLOR,
        tags=("graph", "node", node_tag, "node-label"),
    )

    canvas.create_oval(
        x0 + width / 2 - EDGE_CONNECTOR_RADIUS,
        y0 - EDGE_CONNECTOR_RADIUS,
        x0 + width / 2 + EDGE_CONNECTOR_RADIUS,
        y0 + EDGE_CONNECTOR_RADIUS,
        fill=EDGE_CONNECTOR_BG_COLOR,
        outline="#000000",
        tags=("graph", node_tag, "node-edge-connector", "connector-0"),
    )

    canvas.create_oval(
        x0 + width / 2 - EDGE_CONNECTOR_RADIUS,
        y0 + height - EDGE_CONNECTOR_RADIUS,
        x0 + width / 2 + EDGE_CONNECTOR_RADIUS,
        y0 + height + EDGE_CONNECTOR_RADIUS,
        fill=EDGE_CONNECTOR_BG_COLOR,
        outline="#000000",
        tags=("graph", node_tag, "node-edge-connector", "connector-1"),
    )


def render_edge(edge: Edge):
    source_id = edge.get_source_id()
    dest_id = edge.get_dest_id()

    source_connector, dest_connector = edge_connectors.get(
        edge.get_id(),
        (0, 0),
    )

    source = get_node_connector_position(source_id, source_connector)
    dest = get_node_connector_position(dest_id, dest_connector)

    if source is None or dest is None:
        return

    item = canvas.create_line(
        *source,
        *dest,
        fill=EDGE_CONNECTOR_BG_COLOR,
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
        direction_items[edge.get_id()] = triangle

    edge_items[edge.get_id()] = item


def render(event: GraphEvent | None = None):
    canvas.delete("graph")
    edge_items.clear()
    direction_items.clear()

    nodes = graph.get_nodes()
    edges = graph.get_edges()

    node_ids = {node.get_id() for node in nodes}
    edge_ids = {edge.get_id() for edge in edges}

    for node_id in list(node_positions):
        if node_id not in node_ids:
            del node_positions[node_id]

    for edge_id in list(edge_connectors):
        if edge_id not in edge_ids:
            del edge_connectors[edge_id]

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

    context_menu_node_id = get_node_id(item)

    if context_menu_node_id is None:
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

    context_menu_edge_id = get_edge_id(item)

    if context_menu_edge_id is None:
        return

    edge_context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("edge", "<Button-3>", open_edge_menu)

# Hover Events


def on_mouse_enter(e: Event):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    tags = canvas.gettags(item)

    if "node-edge-connector" in tags:
        canvas.itemconfig(item, fill=NODE_BORDER_COLOR_SELECTED)

    elif "node-label" in tags:
        canvas.itemconfig(item, fill=NODE_TEXT_COLOR_HOVER)

    elif "node-container" in tags:
        canvas.itemconfig(item, fill=NODE_BG_COLOR_HOVER)

    node_id = get_node_id(item)
    node = graph.get_node(node_id)

    if node:
        tooltip.set_head(f"Node #{node_id}")

        text = f"Connections: {len(node.get_edges_id())}\n"

        if len(node.get_edges_id()) > 0:
            for neighbor in graph.get_neighbors(node):
                text += f"Connected to node #{neighbor.get_id()}\n"

        tooltip.set_content(text)

    tooltip.show(e)


def on_mouse_leave(e: Event):
    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    tags = canvas.gettags(item)

    if "node-edge-connector" in tags:
        canvas.itemconfig(item, fill=EDGE_CONNECTOR_BG_COLOR)

    elif "node-label" in tags:
        canvas.itemconfig(item, fill=NODE_TEXT_COLOR)

    elif "node-container" in tags:
        canvas.itemconfig(item, fill=NODE_BG_COLOR)

    tooltip.hide(e)


canvas.tag_bind("node", "<Enter>", on_mouse_enter)
canvas.tag_bind("node", "<Leave>", on_mouse_leave)


# Focus Event


def focus(item: int | None):
    global focused_item

    if focused_item is not None:
        tags = canvas.gettags(focused_item)

        if "node-container" in tags:
            canvas.itemconfig(
                focused_item,
                outline=NODE_BORDER_COLOR,
            )

    focused_item = None

    if item is None:
        return

    tags = canvas.gettags(item)

    if "node-container" not in tags:
        return

    focused_item = item

    canvas.itemconfig(
        focused_item,
        outline=NODE_BORDER_COLOR_SELECTED,
    )


# Mouse Events


def on_mouse_press(e: Event):
    global \
        dragged_node_tag, \
        last_mouse_position, \
        edge_source_id, \
        is_focused_on_edge, \
        edge_source_connector

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        focus(None)
        return

    tags = canvas.gettags(item)
    node_tag = get_node_tag(item)

    if node_tag is None:
        focus(None)
        return

    node_id = node_tag.removeprefix("node_id_")

    if "node-edge-connector" in tags:
        position = get_connector_position(item)

        if position is None:
            return

        focus(None)

        dragged_node_tag = None
        last_mouse_position = None

        edge_source_id = node_id
        edge_source_connector = get_connector_index(item)

        if edge_source_connector is None:
            edge_source_id = None
            return

        is_focused_on_edge = True

        canvas.coords(
            line_id,
            position[0],
            position[1],
            e.x,
            e.y,
        )

        canvas.itemconfig(line_id, state="normal")
        canvas.tag_raise(line_id)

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

    dragged_node_tag = node_tag
    last_mouse_position = (e.x, e.y)

    focus(tag)


def on_mouse_motion(e: Event):
    global last_mouse_position

    if is_focused_on_edge:
        coords = canvas.coords(line_id)

        if len(coords) == 4:
            canvas.coords(
                line_id,
                coords[0],
                coords[1],
                e.x,
                e.y,
            )

        return

    if dragged_node_tag is None or last_mouse_position is None:
        return

    previous_x, previous_y = last_mouse_position

    dx = e.x - previous_x
    dy = e.y - previous_y

    if dx == 0 and dy == 0:
        return

    canvas.move(dragged_node_tag, dx, dy)  # pyright: ignore[reportUnknownMemberType]

    node_id = dragged_node_tag.removeprefix("node_id_")

    x0, y0 = node_positions[node_id]
    node_positions[node_id] = (x0 + dx, y0 + dy)

    update_connected_edges(node_id)

    last_mouse_position = (e.x, e.y)


def on_mouse_release(e: Event):
    global \
        dragged_node_tag, \
        last_mouse_position, \
        edge_source_id, \
        edge_source_connector, \
        is_focused_on_edge

    if is_focused_on_edge:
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

            candidate_id = get_node_id(item)

            if candidate_id is None or candidate_id == edge_source_id:
                continue

            connector_index = get_connector_index(item)

            if connector_index is None:
                continue

            target_id = candidate_id
            target_connector = connector_index
            break

        if (
            edge_source_id is not None
            and edge_source_connector is not None
            and target_id is not None
            and target_connector is not None
        ):
            source = graph.get_node(edge_source_id)
            dest = graph.get_node(target_id)

            if source is not None and dest is not None:
                edge = graph.connect_nodes(source, dest)

                if edge:
                    edge_connectors[edge.get_id()] = (
                        edge_source_connector,
                        target_connector,
                    )

                    graph.add_edge(edge)

        canvas.coords(line_id, 0, 0, 0, 0)
        canvas.itemconfig(line_id, state="hidden")

        edge_source_id = None
        edge_source_connector = None
        is_focused_on_edge = False

    dragged_node_tag = None
    last_mouse_position = None


canvas.bind("<ButtonPress-1>", on_mouse_press)
canvas.bind("<B1-Motion>", on_mouse_motion)
canvas.bind("<ButtonRelease-1>", on_mouse_release)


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
