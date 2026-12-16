from pathlib import Path
from random import randint
from tkinter import Button, Canvas, Event, Menu, PhotoImage, Tk, simpledialog

from core import Graph, GraphEvent, Node

graph = Graph()
CANVAS_BG_COLOR = "#000000"
NODE_BG_COLOR = "#131313"
NODE_BG_COLOR_HOVER = "#343435"
NODE_BORDER_COLOR = "#e9e4e4"
NODE_BORDER_COLOR_SELECTED = "#1C7905"
NODE_TEXT_COLOR = "#f0ebeb"
NODE_TEXT_COLOR_HOVER = "#838282"

root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)
root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")
root.attributes("-topmost", True)  # type: ignore

canvas = Canvas(root, bg=CANVAS_BG_COLOR, width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
canvas.pack()

# Perform basic operation such as adding/removing node and clearing graph
operations = {  # type: ignore
    "add": {
        "img_path": Path.cwd() / "assets" / "images" / "add.png",
        "command": lambda: graph.add_node(),
    },
    "remove": {
        "img_path": Path.cwd() / "assets" / "images" / "remove.png",
        "command": lambda: graph.remove_node(),
    },
    "clear": {
        "img_path": Path.cwd() / "assets" / "images" / "clear.png",
        "command": lambda: graph.clear(),
    },
}

images: list[PhotoImage] = []

for i, op in enumerate(operations):  # type: ignore
    image = PhotoImage(file=operations[op]["img_path"]).subsample(10, 10)  # type: ignore
    images.append(image)

    command = operations[op]["command"]  # type: ignore
    button = Button(canvas, image=image, command=command)  # type: ignore

    button.place(relx=0.05, rely=0.80 + i * 0.05)


focused_item: int | None = None
context_menu_node_id: str | None = None


def render_node(node: Node):
    x0 = randint(50, SCREEN_WIDTH - 100)
    y0 = randint(50, SCREEN_HEIGHT - 100)
    width, height, radius = 100, 50, 30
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

    node_tag = f"node_id_{node.id()}"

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


def render(event: GraphEvent | None = None):
    canvas.delete("graph")

    nodes = graph.nodes()

    for node in nodes:
        render_node(node)


graph.add_observer(render)


def copy():
    node = graph.node_by_id(context_menu_node_id)

    if node is None:
        return

    copy = node.copy()
    graph.add_nodes(copy)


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
    node = items[0] if items else None

    if node is None:
        return

    tags = canvas.gettags(node)
    node_tag = next(
        (tag for tag in tags if tag.startswith("node_id_")),
        None,
    )

    if node_tag is None:
        return

    context_menu_node_id = node_tag.removeprefix("node_id_")
    context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("graph", "<Button-3>", open_menu)


def on_mouse_enter(e: Event):
    items = canvas.find_withtag("current")
    node = items[0] if items else None

    if node is None:
        return

    if "node-label" in canvas.gettags(node):
        canvas.itemconfig(node, fill=NODE_TEXT_COLOR_HOVER)
    else:
        canvas.itemconfig(node, fill=NODE_BG_COLOR_HOVER)


def on_mouse_leave(e: Event):
    items = canvas.find_withtag("current")
    node = items[0] if items else None

    if node is None:
        return

    if "node-label" in canvas.gettags(node):
        canvas.itemconfig(node, fill=NODE_TEXT_COLOR)
    else:
        canvas.itemconfig(node, fill=NODE_BG_COLOR)


canvas.tag_bind(
    "graph",
    "<Enter>",
    on_mouse_enter,
)

canvas.tag_bind("graph", "<Leave>", on_mouse_leave)


def focus(e: Event):
    global focused_item

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item == focused_item:
        return

    if focused_item is not None and "node-label" not in canvas.gettags(focused_item):
        canvas.itemconfig(
            focused_item,
            outline=NODE_BORDER_COLOR,
        )

    focused_item = item

    if focused_item is not None and "node-label" not in canvas.gettags(focused_item):
        canvas.itemconfig(
            focused_item,
            outline=NODE_BORDER_COLOR_SELECTED,
        )


canvas.bind("<Button-1>", focus)


def drag(e: Event):
    items = canvas.find_withtag("current")
    node = items[0] if items else None

    if node is None:
        return

    tags = canvas.gettags(node)
    bbox = canvas.bbox(node)

    x0, y0, x1, y1 = bbox

    width = x1 - x0
    height = y1 - y0

    target_x = e.x - width / 2
    target_y = e.y - height / 2

    dx = target_x - x0
    dy = target_y - y0

    node_tag = next(tag for tag in tags if tag.startswith("node_id_"))
    canvas.move(node_tag, dx, dy)  # pyright: ignore[reportUnknownMemberType]


canvas.tag_bind("graph", "<B1-Motion>", drag)

render()
root.mainloop()
