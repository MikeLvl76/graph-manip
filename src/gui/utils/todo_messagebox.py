from tkinter import Misc, messagebox


def todo_messagebox(parent: Misc) -> None:
    messagebox.showerror(
        parent=parent,
        title="Feature",
        message="Feature will be added soon!",
        icon="warning",
    )
