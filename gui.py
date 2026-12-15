from pathlib import Path
from tkinter import Button, Canvas, PhotoImage, Tk

from core import Graph

graph = Graph()

root = Tk()
screen_width = int(root.winfo_screenwidth() * 0.8)
screen_height = int(root.winfo_screenheight() * 0.8)
root.geometry(f"{screen_width}x{screen_height}")
root.resizable(False, False)
root.title("Graph Manipulation")

canvas = Canvas(root, bg="#000000", width=screen_width, height=screen_height)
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

root.mainloop()
