import platform
from tkinter import (
    Canvas,
    Tk,
    filedialog,
    messagebox,
    simpledialog,
)

from src.core.file.read import read_graph
from src.core.file.writer import write_graph
from src.core.graph import Graph
from src.core.node import Node
from src.gui.events.edge.context_menu import open_edge_menu
from src.gui.events.edge.hover import on_edge_enter, on_edge_leave
from src.gui.events.misc.zoom import on_zoom, zoom
from src.gui.events.node.context_menu import open_node_menu
from src.gui.events.node.drag import (
    on_mouse_motion_node,
    on_mouse_press_node,
    on_mouse_release_node,
)
from src.gui.events.node.hover import on_node_enter, on_node_leave
from src.gui.render.askpick import (
    ask_multiple_pick_value,
    ask_pick_value,
)
from src.gui.render.graph import render_graph
from src.gui.render.toolbar import add_menu, add_sub_menu, add_toolbar
from src.gui.utils.state import WidgetState
from src.gui.utils.style import RenderStyle
from src.gui.utils.tooltip import Tooltip

graph = Graph()
root = Tk()
SCREEN_WIDTH = int(root.winfo_screenwidth() * 0.8)
SCREEN_HEIGHT = int(root.winfo_screenheight() * 0.8)

root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.resizable(False, False)
root.title("Graph Manipulation")
root.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

toolbar = add_toolbar(root)

canvas = Canvas(
    root,
    bg=RenderStyle.CANVAS_BG_COLOR.value,
    width=SCREEN_WIDTH,
    height=SCREEN_HEIGHT - toolbar.winfo_height(),
)
canvas.pack()

tooltip = Tooltip(root)


def import_file(replace: bool):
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


file_menu = add_menu(
    toolbar,
    "File",
    ("Save as", save_as_file),
)

add_sub_menu(
    file_menu,
    "Import",
    ("Keep current", lambda: import_file(False)),
    ("Replace current", lambda: import_file(True)),
)

view_menu = add_menu(
    toolbar,
    "View",
)

add_sub_menu(
    view_menu,
    "Zoom",
    ("In", lambda: zoom("in", canvas, widget_state)),
    ("Out", lambda: zoom("out", canvas, widget_state)),
)


def add_node():
    label = simpledialog.askstring(
        parent=root, title="Add Node", prompt="Type label", initialvalue="Node"
    )

    if not label:
        return

    graph.add_node(Node(label))


def remove_node():
    id = ask_pick_value(
        root,
        "Remove Node",
        "Pick id to remove matching node",
        [n.get_id() for n in graph.get_nodes()],
    )

    if not id:
        return

    graph.remove_node_by_id(id)


def add_edge():
    values = ask_multiple_pick_value(
        root,
        "Add Edge",
        ("Select source", [n.get_id() for n in graph.get_nodes()]),
        ("Select dest", [n.get_id() for n in graph.get_nodes()]),
    )

    if len(values) != 2:
        return

    (source, dest) = values

    if not source or not dest or source == dest:
        return

    edge = graph.connect_nodes_by_id(source, dest)

    if not edge:
        return

    graph.add_edge(edge)


def remove_edge():
    id = ask_pick_value(
        root,
        "Remove Edge",
        "Pick id to remove matching edge",
        [e.get_id() for e in graph.get_edges()],
    )

    if not id:
        return

    graph.remove_edge_by_id(id)


graph_menu = add_menu(
    toolbar,
    "Graph",
    ("Clear", graph.clear),
)

add_sub_menu(
    graph_menu,
    "Show",
    ("Info", lambda: print("Show Infos")),
)
add_sub_menu(graph_menu, "Add", ("Node", add_node), ("Edge", add_edge))
add_sub_menu(
    graph_menu,
    "Remove",
    ("Node", remove_node),
    ("Edge", remove_edge),
)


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


# Node/Edge context menu
canvas.tag_bind("node", "<Button-3>", lambda e: open_node_menu(e, canvas, graph))
canvas.tag_bind("edge", "<Button-3>", lambda e: open_edge_menu(e, canvas, graph))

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


# Zoom event
## Windows/macOS
if platform.system() in ("Windows", "Darwin"):
    canvas.bind("<MouseWheel>", lambda e: on_zoom(e, canvas, widget_state))
## Linux
elif platform.system() == "Linux":
    canvas.bind("<Button-4>", lambda e: on_zoom(e, canvas, widget_state))
    canvas.bind("<Button-5>", lambda e: on_zoom(e, canvas, widget_state))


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
