from collections.abc import Callable
from pathlib import Path
from tkinter import Button, Canvas

from PIL import Image, ImageTk


def render_toolbar(
    canvas: Canvas,
    operations: list[tuple[str, Callable[..., None]]],
) -> list[tuple[int, Image.Image, ImageTk.PhotoImage]]:
    images: list[tuple[int, Image.Image, ImageTk.PhotoImage]] = []

    for i, (name, command) in enumerate(operations):
        path = Path.cwd() / "assets" / "images" / f"{name}.png"

        with Image.open(path) as image:
            width, height = image.size

            image = image.resize(
                (max(1, width // 10), max(1, height // 10)),
                Image.Resampling.LANCZOS,
            )

            photo_image = ImageTk.PhotoImage(image)

        button = Button(
            canvas,
            image=photo_image,
            command=command,
            name=f"{name}_btn",
        )
        button.place(relx=0.025, rely=0.70 + i * 0.05)

        images.append((button.winfo_id(), image, photo_image))

    return images
