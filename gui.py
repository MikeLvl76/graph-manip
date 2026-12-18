from pathlib import Path
from random import randint
from tkinter import (
    Button,
    Canvas,
    Event,
    Frame,
    Label,
    Menu,
    PhotoImage,
    Tk,
    Toplevel,
    simpledialog,
)
from tkinter.ttk import Separator

from core import Edge, Graph, GraphEvent, Node


class Tooltip:
    __master: Tk
    __popup: Toplevel
    __head: Label
    __content: Label

    def __init__(self, master: Tk):
        self.__master = master

        self.__popup = Toplevel(self.__master)
        self.__popup.withdraw()
        self.__popup.overrideredirect(True)
        self.__popup.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

        frame = Frame(self.__popup, borderwidth=1, relief="solid")
        frame.pack(expand=True, fill="both")

        self.__head = Label(frame, state="disabled")
        self.__head.pack(padx=8, pady=4)

        Separator(frame).pack(side="top", fill="x", pady=2)

        self.__content = Label(frame, state="disabled")
        self.__content.pack(padx=8, pady=4)

    def set_head(self, text: str):
        self.__head.config(text=text, state="normal")

    def set_content(self, text: str):
        self.__content.config(text=text, state="normal")

    def show(self, e: Event, item: int):
        offset = 5

        x = e.x_root + offset
        y = e.y_root + offset
        self.__popup.geometry(f"+{x}+{y}")
        self.__popup.deiconify()
        self.__popup.lift()  # pyright: ignore[reportUnknownMemberType]

    def hide(self, e: Event):
        if self.__popup and self.__popup.winfo_exists():
            self.__popup.withdraw()

    def cleanup(self, e: Event):
        if self.__popup and self.__popup.winfo_exists() and e.widget == self.__master:
            self.__popup.destroy()


CANVAS_BG_COLOR = "#000000"
NODE_BG_COLOR = "#131313"
NODE_BG_COLOR_HOVER = "#343435"
NODE_BORDER_COLOR = "#e9e4e4"
NODE_BORDER_COLOR_SELECTED = "#1C7905"
NODE_TEXT_COLOR = "#f0ebeb"
NODE_TEXT_COLOR_HOVER = "#838282"

NODE_WIDTH = 100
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


def add_node():
    graph.add_node()


def remove_node():
    graph.remove_node()


def clear_graph():
    graph.clear()


operations = [
    ("add", add_node),
    ("remove", remove_node),
    ("clear", clear_graph),
]

images: list[PhotoImage] = []

for i, (name, command) in enumerate(operations):
    image = PhotoImage(file=Path.cwd() / "assets" / "images" / f"{name}.png").subsample(
        10, 10
    )

    images.append(image)

    button = Button(canvas, image=image, command=command)
    button.place(relx=0.05, rely=0.80 + i * 0.05)


# Widget state handlers

focused_item: int | None = None
context_menu_node_id: str | None = None

node_positions: dict[str, tuple[float, float]] = {}
edge_items: dict[str, int] = {}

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
    for edge in graph.edges():
        source_id = edge.source().id()
        dest_id = edge.dest().id()

        if node_id not in (source_id, dest_id):
            continue

        source_connector, dest_connector = edge_connectors.get(
            str(edge.id()),
            (0, 0),
        )

        source = get_node_connector_position(source_id, source_connector)
        dest = get_node_connector_position(dest_id, dest_connector)

        if source is None or dest is None:
            continue

        item = edge_items.get(str(edge.id()))

        if item is not None:
            canvas.coords(item, *source, *dest)


# Rendering Graph


def render_node(node: Node):
    node_id = node.id()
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
        tags=("graph", node_tag, "node-container"),
        smooth=True,
        splinesteps=128,
    )

    canvas.create_text(
        x0 + width / 2,
        y0 + height / 2,
        text=node.label(),
        fill=NODE_TEXT_COLOR,
        tags=("graph", node_tag, "node-label"),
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
    source_id = edge.source().id()
    dest_id = edge.dest().id()

    source_connector, dest_connector = edge_connectors.get(
        str(edge.id()),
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
        tags=("graph", "edge", f"edge_id_{edge.id()}"),
    )

    edge_items[str(edge.id())] = item


def render(event: GraphEvent | None = None):
    canvas.delete("graph")
    edge_items.clear()

    nodes = graph.nodes()
    edges = graph.edges()

    node_ids = {node.id() for node in nodes}
    edge_ids = {str(edge.id()) for edge in edges}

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


def copy():
    node = graph.node_by_id(context_menu_node_id)

    if node is None:
        return

    copied = node.copy()
    graph.add_nodes(copied)


def rename():
    node = graph.node_by_id(context_menu_node_id)

    if node is None:
        return

    result = simpledialog.askstring(
        "Rename label",
        "Enter new label:",
        initialvalue=node.label(),
        parent=root,
    )

    if result:
        graph.rename_node(node, result)


def remove():
    node = graph.node_by_id(context_menu_node_id)

    if node is None:
        return

    graph.remove_nodes(node)


context_menu = Menu(canvas, tearoff=0)
context_menu.add_command(label="Copy", command=copy)
context_menu.add_command(label="Rename", command=rename)
context_menu.add_separator()
context_menu.add_command(label="Remove", command=remove)


def open_menu(e: Event):
    global context_menu_node_id

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    context_menu_node_id = get_node_id(item)

    if context_menu_node_id is None:
        return

    context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("graph", "<Button-3>", open_menu)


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
    node = graph.node_by_id(node_id)

    if node:
        tooltip.set_head(f"Node #{node_id}")

        text = f"Connections: {len(node.edges())}"

        if node.has_connections():
            for n in node.neighbors():
                text += "\n" + f"Connected to node #{n.id()}\n"

        tooltip.set_content(text)

    tooltip.show(e, item)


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


canvas.tag_bind("graph", "<Enter>", on_mouse_enter)
canvas.tag_bind("graph", "<Leave>", on_mouse_leave)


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
            source = graph.node_by_id(edge_source_id)
            dest = graph.node_by_id(target_id)

            if source is not None and dest is not None:
                edge = Edge(source, dest, "left")

                edge_connectors[str(edge.id())] = (
                    edge_source_connector,
                    target_connector,
                )

                graph.add_edges(edge)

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
    n = 100
    start_x0, start_y0, start_x1, start_y1 = 0, 5, 5, 10
    gap = 15

    for i in range(n):
        for j in range(n):
            if i % 9 != 0 and j % 9 != 0:
                continue

            x0 = start_x0 + i * gap
            y0 = start_y0 + j * gap

            x1 = start_x1 + i * gap
            y1 = start_y1 + j * gap

            canvas.create_oval(
                x0,
                y0,
                x1,
                y1,
                fill="#8b8888",
                width=2,
                tags=("background", f"point_{i}{j}"),
            )


draw_background()
render()

root.bind("<Destroy>", tooltip.cleanup)
root.mainloop()
