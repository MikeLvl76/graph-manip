from tkinter import Canvas, Event
from typing import Final, Literal

from src.gui.utils.state import WidgetState

__all__ = ["on_zoom", "zoom"]

ZOOM_IN_FACTOR: Final[float] = 1 / 1.01
ZOOM_OUT_FACTOR: Final[float] = 1.01
MIN: Final[float] = 0.5
MAX: Final[float] = 2.0


def zoom(kind: Literal["in", "out"], canvas: Canvas, widget_state: WidgetState) -> None:
    factor = ZOOM_IN_FACTOR if kind == "in" else ZOOM_OUT_FACTOR
    prev = widget_state.zoom_factor
    curr = max(MIN, min(MAX, prev * factor))

    if curr == prev:
        return

    scale = curr / prev
    widget_state.zoom_factor = prev

    x, y = (
        canvas.canvasx(canvas.winfo_width() / 2),
        canvas.canvasy(canvas.winfo_height() / 2),
    )
    canvas.scale("all", x, y, scale, scale)


def on_zoom(e: Event, canvas: Canvas, widget_state: WidgetState) -> None:
    factor = 1.0

    if e.num == 4 or e.delta > 0:
        factor = ZOOM_OUT_FACTOR
    elif e.num == 5 or e.delta < 0:
        factor = ZOOM_IN_FACTOR
    else:
        return

    prev = widget_state.zoom_factor
    curr = max(MIN, min(MAX, prev * factor))

    if curr == prev:
        return

    scale = curr / prev
    widget_state.zoom_factor = prev

    x, y = canvas.canvasx(float(e.x)), canvas.canvasy(float(e.y))
    canvas.scale("all", x, y, scale, scale)
