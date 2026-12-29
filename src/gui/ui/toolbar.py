from collections.abc import Callable
from tkinter import Menu, Misc, ttk


def add_toolbar(parent: Misc) -> ttk.Frame:
    toolbar = ttk.Frame(parent, padding=(4, 4))
    toolbar.pack(side="top", fill="x")

    return toolbar


def add_menu(
    toolbar: ttk.Frame, name: str, *commands: tuple[str, Callable[..., None]]
) -> Menu:
    button = ttk.Menubutton(toolbar, text=name)
    menu = Menu(button, tearoff=0)

    for label, cmd in commands:
        menu.add_command(label=label, command=cmd)

    button["menu"] = menu
    button.pack(side="left", padx=4)

    return menu


def add_sub_menu(
    menu: Menu, name: str, *commands: tuple[str, Callable[..., None]]
) -> None:
    submenu = Menu(menu)

    for label, cmd in commands:
        submenu.add_command(label=label, command=cmd)

    menu.add_cascade(label=name, menu=submenu)
