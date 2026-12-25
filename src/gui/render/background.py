from tkinter import Canvas


def render_background(canvas: Canvas, screen: tuple[int, int]):
    spacing = 15
    major_spacing = 9

    width, height = screen

    start_x = int((width % spacing) / 2)
    start_y = int((height % spacing) / 2)

    for i, x in enumerate(range(start_x, width + spacing * 2, spacing)):
        for j, y in enumerate(range(start_y, height + spacing * 2, spacing)):
            is_major = i % major_spacing == 0 or j % major_spacing == 0

            radius = 3 if is_major else 2

            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="#4B4949" if is_major else "#505050",
                tags=("background", f"point_{i}_{j}"),
            )
