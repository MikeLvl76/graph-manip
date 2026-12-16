from pathlib import Path
from random import randint
from tkinter import Button, Canvas, PhotoImage, Tk

from core import Graph, GraphEvent

graph = Graph()
CANVAS_BG_COLOR = "#000000"
NODE_BG_COLOR = "#131313"
NODE_BG_COLOR_HOVER = "#343435"
NODE_BORDER_COLOR = "#e9e4e4"
NODE_TEXT_COLOR = "#f0ebeb"

root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)
root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")

canvas = Canvas(root, bg=CANVAS_BG_COLOR, width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
canvas.pack()


def render(event: GraphEvent | None = None):
    canvas.delete("graph_nodes")

    nodes = graph.nodes()

    for node in nodes:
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

        canvas.create_polygon(
            points,
            outline=NODE_BORDER_COLOR,
            fill=NODE_BG_COLOR,
            tags="graph_nodes",
            smooth=True,
            splinesteps=128,
        )

        canvas.create_text(
            x0 + width / 2,
            y0 + height / 2,
            text=node.label(),
            fill=NODE_TEXT_COLOR,
            tags="graph_nodes",
        )


graph.add_observer(render)

render()

canvas.tag_bind(
    "graph_nodes",
    "<Enter>",
    lambda e: canvas.itemconfig(
        e.widget.find_withtag("current"),  # type: ignore
        fill=NODE_BG_COLOR_HOVER,
    ),
)

canvas.tag_bind(
    "graph_nodes",
    "<Leave>",
    lambda e: canvas.itemconfig(e.widget.find_withtag("current"), fill=NODE_BG_COLOR),  # type: ignore
)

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

root.mainloop()
