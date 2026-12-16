from pathlib import Path
from random import randint
from tkinter import Button, Canvas, Event, PhotoImage, Tk

from core import Graph, GraphEvent, Node

graph = Graph()
CANVAS_BG_COLOR = "#000000"
NODE_BG_COLOR = "#131313"
NODE_BG_COLOR_HOVER = "#343435"
NODE_BORDER_COLOR = "#e9e4e4"
NODE_BORDER_COLOR_SELECTED = "#1C7905"
NODE_TEXT_COLOR = "#f0ebeb"

root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)
root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")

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


canvas.tag_bind(
    "node-container",
    "<Enter>",
    lambda e: canvas.itemconfig(
        e.widget.find_withtag("current"),  # type: ignore
        fill=NODE_BG_COLOR_HOVER,
    ),
)

canvas.tag_bind(
    "node-container",
    "<Leave>",
    lambda e: canvas.itemconfig(e.widget.find_withtag("current"), fill=NODE_BG_COLOR),  # type: ignore
)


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
