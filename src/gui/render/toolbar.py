from collections.abc import Callable
from pathlib import Path
from tkinter import Button, Canvas, PhotoImage


def render_toolbar(
    canvas: Canvas, operations: list[tuple[str, Callable[..., None]]]
) -> list[PhotoImage]:
    images: list[PhotoImage] = []

    for i, (name, command) in enumerate(operations):
        image = PhotoImage(
            file=Path.cwd() / "assets" / "images" / f"{name}.png"
        ).subsample(10, 10)

        images.append(image)

        button = Button(canvas, image=image, command=command, name=f"{name}_btn")
        button.place(relx=0.05, rely=0.80 + i * 0.05)

    return images
