import platform
from tkinter import (
    Canvas,
    Tk,
)

from src.core.graph import Graph
from src.gui.events.edge.context_menu import open_edge_menu
from src.gui.events.edge.hover import on_edge_enter, on_edge_leave
from src.gui.events.misc.zoom import on_zoom
from src.gui.events.node.context_menu import open_node_menu
from src.gui.events.node.drag import (
    on_mouse_motion_node,
    on_mouse_press_node,
    on_mouse_release_node,
)
from src.gui.events.node.hover import on_node_enter, on_node_leave
from src.gui.render.background import render_background
from src.gui.render.graph import render_graph
from src.gui.render.toolbar.algo_menu import render_algo_menu
from src.gui.render.toolbar.file_menu import render_file_menu
from src.gui.render.toolbar.graph_menu import render_graph_menu
from src.gui.render.toolbar.help_menu import render_help_menu
from src.gui.render.toolbar.view_menu import render_view_menu
from src.gui.ui.toolbar import add_toolbar
from src.gui.ui.tooltip import Tooltip
from src.gui.utils.state import WidgetState
from src.gui.utils.style import RenderStyle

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

render_file_menu(root, toolbar, graph)
render_view_menu(toolbar, canvas, widget_state)
render_graph_menu(root, toolbar, graph)
render_algo_menu(root, toolbar)
render_help_menu(root, toolbar)

# Observe graph renderer
graph.add_observer(
    lambda e: render_graph(
        canvas, (SCREEN_WIDTH, SCREEN_HEIGHT), widget_state, graph, RenderStyle, e
    )
)


# Node/Edge context menu
canvas.tag_bind("node", "<Button-3>", lambda e: open_node_menu(e, canvas, graph))
canvas.tag_bind("edge", "<Button-3>", lambda e: open_edge_menu(e, canvas, graph))

tooltip = Tooltip(root)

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


render_background(
    canvas,
    (-SCREEN_WIDTH, SCREEN_WIDTH * 2),
    (-SCREEN_HEIGHT, SCREEN_HEIGHT * 2),
)
render_graph(
    canvas,
    (SCREEN_WIDTH, SCREEN_HEIGHT),
    widget_state,
    graph,
    RenderStyle,
)

root.bind("<Destroy>", tooltip.cleanup)
root.mainloop()
