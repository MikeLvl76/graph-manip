from tkinter import Misc, ttk

from src.gui.ui.toolbar import add_menu, add_sub_menu
from src.gui.utils.todo_messagebox import todo_messagebox


def render_algo_menu(root: Misc, toolbar: ttk.Frame) -> None:
    algo_menu = add_menu(
        toolbar,
        "Algorithm",
    )

    add_sub_menu(
        algo_menu,
        "Shortest Path",
        ("Dijkstra", lambda: todo_messagebox(root)),
        ("A*", lambda: todo_messagebox(root)),
    )

    add_sub_menu(
        algo_menu,
        "Traversal",
        ("BFS", lambda: todo_messagebox(root)),
        ("DFS", lambda: todo_messagebox(root)),
    )

    add_sub_menu(
        algo_menu,
        "Tree",
        ("Kruskal Algorithm", lambda: todo_messagebox(root)),
        ("Prim Algorithm", lambda: todo_messagebox(root)),
    )
