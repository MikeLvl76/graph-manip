from tkinter import Canvas


def set_node_focus(
    canvas: Canvas,
    previous_item: int | None,
    new_item: int | None,
    tag: str,
    default_color: str,
    focused_color: str,
) -> int | None:
    if previous_item is not None and tag in canvas.gettags(previous_item):
        canvas.itemconfig(previous_item, outline=default_color)

    if new_item is None or tag not in canvas.gettags(new_item):
        return None

    canvas.itemconfig(new_item, outline=focused_color)

    return new_item
