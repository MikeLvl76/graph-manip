from tkinter import Canvas


def render_background(
    canvas: Canvas,
    width: tuple[int, int],
    height: tuple[int, int],
):
    step = 100
    for x in range(*width, step):
        for y in range(*height, step):
            canvas.create_line(
                x,
                y,
                x + step,
                y,
                fill="#565555",
                width=2,
                smooth=True,
            )

            canvas.create_line(
                x,
                y + step,
                x,
                y,
                fill="#565555",
                width=2,
                smooth=True,
            )
