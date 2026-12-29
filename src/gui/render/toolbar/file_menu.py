from tkinter import Misc, filedialog, messagebox, ttk

from src.core.file.read import read_graph
from src.core.file.writer import write_graph
from src.core.graph import Graph
from src.gui.ui.toolbar import add_menu, add_sub_menu

__all__ = ["render_file_menu"]


def import_file(root: Misc, graph: Graph, replace: bool):
    file = filedialog.askopenfile(
        mode="r",
        title="Upload graph file",
        filetypes=[("JSON file", "*.json")],
    )

    if not file:
        messagebox.showerror(
            parent=root,
            title="Import error",
            message="Could not import file",
            icon="error",
        )
        return

    g = read_graph(file)

    if not g:
        messagebox.showerror(
            parent=root,
            title="Process error",
            message="Could not create graph",
            icon="error",
        )
        return

    if replace:
        graph.clear()

    graph.extend(g)


def save_as_file(root: Misc, graph: Graph):
    file = filedialog.asksaveasfile(
        title="Save as",
        defaultextension=".json",
        filetypes=[("JSON file", "*.json")],
    )

    if not file:
        messagebox.showerror(
            parent=root,
            title="Save error",
            message="Could not save file",
            icon="error",
        )
        return

    file.write(write_graph(graph))
    file.close()


def render_file_menu(root: Misc, toolbar: ttk.Frame, graph: Graph):
    file_menu = add_menu(
        toolbar,
        "File",
        ("Save as", lambda: save_as_file(root, graph)),
    )

    add_sub_menu(
        file_menu,
        "Import",
        ("Keep current", lambda: import_file(root, graph, False)),
        ("Replace current", lambda: import_file(root, graph, True)),
    )
