from tkinter import Canvas, Tk

root = Tk()
screen_width = int(root.winfo_screenwidth() * 0.8)
screen_height = int(root.winfo_screenheight() * 0.8)
root.geometry(f"{screen_width}x{screen_height}")
root.resizable(False, False)
root.title("Graph Manipulation")

canvas = Canvas(root, bg="#000000", width=screen_width, height=screen_height)
canvas.pack()

root.mainloop()
