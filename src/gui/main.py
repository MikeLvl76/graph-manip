import platform
from collections.abc import Callable
from tkinter import (
    Canvas,
    Event,
    Tk,
    filedialog,
    messagebox,
    simpledialog,
)

from src.core.file.read import read_graph
from src.core.file.writer import write_graph
from src.core.graph import Graph
from src.gui.events.edge_hover import on_edge_enter, on_edge_leave
from src.gui.events.node_drag import (
    on_mouse_motion_node,
    on_mouse_press_node,
    on_mouse_release_node,
)
from src.gui.events.node_hover import on_node_enter, on_node_leave
from src.gui.render.context_menu import render_menu
from src.gui.render.graph import render_graph
from src.gui.render.toolbar import render_toolbar
from src.gui.utils.helpers import (
    get_element_identifiers,
)
from src.gui.utils.state import WidgetState
from src.gui.utils.style import RenderStyle
from src.gui.utils.tooltip import Tooltip

root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)

root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")
root.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]


canvas = Canvas(
    root,
    bg=RenderStyle.CANVAS_BG_COLOR.value,
    width=SCREEN_WIDTH,
    height=SCREEN_HEIGHT,
)
canvas.pack()

graph = Graph()
tooltip = Tooltip(root)


def import_file():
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

    graph.extend(g)


def save_as_file():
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


# Toolbar
operations: list[tuple[str, Callable[..., None]]] = [
    ("import", import_file),
    ("save", save_as_file),
    ("add", lambda: graph.add_node()),
    ("remove", lambda: graph.remove_node(graph.get_last_node())),
    ("clear", lambda: graph.clear()),
]

## Persist images
images = render_toolbar(canvas, operations)


# Widget state handler
widget_state = WidgetState()
widget_state.line_id = canvas.create_line(
    0,
    0,
    0,
    0,
    fill=RenderStyle.LINE_DRAWING_COLOR.value,
    state="hidden",
    width=3,
)


# Observe graph renderer
graph.add_observer(
    lambda e: render_graph(
        canvas, (SCREEN_WIDTH, SCREEN_HEIGHT), widget_state, graph, RenderStyle, e
    )
)


# Node context menu
def copy_node():
    node = graph.get_node(context_menu_node_id)

    if node is None:
        return

    copied = graph.copy_node(node)
    graph.add_node(copied)


def rename_node():
    node = graph.get_node(context_menu_node_id)

    if not node:
        return

    result = simpledialog.askstring(
        "Rename label",
        "Enter new label:",
        initialvalue=node.get_label(),
        parent=root,
    )

    if result:
        graph.update_node(context_menu_node_id, label=result)


def remove_node():
    graph.remove_node(graph.get_node(context_menu_node_id))


node_context_menu = render_menu(
    canvas, ("Copy", copy_node), ("Rename", rename_node), ("Remove", remove_node)
)


def open_node_menu(e: Event):
    global context_menu_node_id

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    context_menu_node_id = get_element_identifiers(canvas, item, "node")[1]
    if len(context_menu_node_id) == 0:
        return

    node_context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("graph", "<Button-3>", open_node_menu)


# Edge context menu
def set_edge_label():
    edge = graph.get_edge(context_menu_edge_id)

    if not edge:
        return

    result = simpledialog.askstring(
        "Rename label",
        "Enter new label:",
        initialvalue=edge.get_label(),
        parent=root,
    )

    if result:
        graph.update_edge(context_menu_edge_id, label=result)


def set_edge_weight():
    edge = graph.get_edge(context_menu_edge_id)

    if not edge:
        return

    result = simpledialog.askfloat(
        "Update weight",
        "Enter new weight:",
        initialvalue=edge.get_weight(),
        parent=root,
    )

    if result:
        graph.update_edge(context_menu_edge_id, weight=result)


def toggle_edge_direction():
    graph.update_edge(context_menu_edge_id, toggle_direction=True)


def remove_edge():
    graph.remove_edge(graph.get_edge(context_menu_edge_id))


edge_context_menu = render_menu(
    canvas,
    ("Rename", set_edge_label),
    ("Update weight", set_edge_weight),
    ("Toggle direction", toggle_edge_direction),
    ("Remove", remove_edge),
)


def open_edge_menu(e: Event):
    global context_menu_edge_id

    items = canvas.find_withtag("current")
    item = items[0] if items else None

    if item is None:
        return

    context_menu_edge_id = get_element_identifiers(canvas, item, "edge")[1]
    if len(context_menu_edge_id) == 0:
        return

    edge_context_menu.tk_popup(e.x_root, e.y_root)


canvas.tag_bind("edge", "<Button-3>", open_edge_menu)

# Node hover event
canvas.tag_bind(
    "node",
    "<Enter>",
    lambda e: on_node_enter(
        e,
        canvas,
        tooltip,
        graph,
        ("node-edge-connector", RenderStyle.NODE_BORDER_COLOR_SELECTED.value),
        ("node-label", RenderStyle.NODE_TEXT_COLOR_HOVER.value),
        ("node-container", RenderStyle.NODE_BG_COLOR_HOVER.value),
    ),
)
canvas.tag_bind(
    "node",
    "<Leave>",
    lambda e: on_node_leave(
        e,
        canvas,
        tooltip,
        ("node-edge-connector", RenderStyle.EDGE_CONNECTOR_BG_COLOR.value),
        ("node-label", RenderStyle.NODE_TEXT_COLOR.value),
        ("node-container", RenderStyle.NODE_BG_COLOR.value),
    ),
)


# Node drag event
canvas.bind(
    "<ButtonPress-1>",
    lambda e: on_mouse_press_node(e, canvas, widget_state, RenderStyle),
)
canvas.bind(
    "<B1-Motion>",
    lambda e: on_mouse_motion_node(e, canvas, widget_state, graph),
)
canvas.bind(
    "<ButtonRelease-1>",
    lambda e: on_mouse_release_node(e, canvas, widget_state, graph),
)

# Edge hover event
canvas.tag_bind(
    "edge",
    "<Enter>",
    lambda e: on_edge_enter(
        e,
        canvas,
        tooltip,
        graph,
        ("edge", RenderStyle.EDGE_BG_COLOR_HOVER.value),
        ("direction", RenderStyle.DIRECTION_BG_COLOR_HOVER.value),
    ),
)

canvas.tag_bind(
    "edge",
    "<Leave>",
    lambda e: on_edge_leave(
        e,
        canvas,
        tooltip,
        ("edge", RenderStyle.EDGE_BG_COLOR.value),
        ("direction", RenderStyle.DIRECTION_BG_COLOR.value),
    ),
)


def on_zoom(e: Event) -> None:
    if e.num == 4 or e.delta > 0:
        factor = 1.01
    elif e.num == 5 or e.delta < 0:
        factor = 1 / 1.01
    else:
        return

    prev = widget_state.zoom_factor
    curr = max(0.5, min(2.0, prev * factor))

    if curr == prev:
        return

    scale = curr / prev
    widget_state.zoom_factor = prev

    x, y = canvas.canvasx(float(e.x)), canvas.canvasy(float(e.y))
    canvas.scale("all", x, y, scale, scale)


# Windows/macOS
if platform.system() in ("Windows", "Darwin"):
    canvas.bind("<MouseWheel>", on_zoom)
# Linux
elif platform.system() == "Linux":
    canvas.bind("<Button-4>", on_zoom)
    canvas.bind("<Button-5>", on_zoom)


# render_background(canvas, (SCREEN_WIDTH, SCREEN_HEIGHT))
render_graph(
    canvas,
    (SCREEN_WIDTH, SCREEN_HEIGHT),
    widget_state,
    graph,
    RenderStyle,
)

root.bind("<Destroy>", tooltip.cleanup)
root.mainloop()
