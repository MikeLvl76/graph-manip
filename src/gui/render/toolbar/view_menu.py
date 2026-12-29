from tkinter import Canvas, ttk

from src.gui.events.misc.zoom import zoom
from src.gui.ui.toolbar import add_menu, add_sub_menu
from src.gui.utils.state import WidgetState


def render_view_menu(toolbar: ttk.Frame, canvas: Canvas, widget_state: WidgetState):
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
