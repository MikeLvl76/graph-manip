from collections.abc import Callable
from tkinter import Canvas, Menu


def add_context_menu(
    canvas: Canvas, *commands: tuple[str, Callable[..., None]]
) -> Menu:
    menu = Menu(canvas, tearoff=0)
    for command in commands:
        label, cb = command
        menu.add_command(label=label, command=cb)

    return menu
