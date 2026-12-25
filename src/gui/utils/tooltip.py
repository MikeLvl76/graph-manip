from tkinter import Event, Frame, Label, Tk, Toplevel
from tkinter.ttk import Separator


class Tooltip:
    __master: Tk
    __popup: Toplevel
    __head: Label
    __content: Label

    def __init__(self, master: Tk):
        self.__master = master

        self.__popup = Toplevel(self.__master)
        self.__popup.withdraw()
        self.__popup.overrideredirect(True)
        self.__popup.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

        frame = Frame(self.__popup, borderwidth=1, relief="solid")
        frame.pack(expand=True, fill="both")

        self.__head = Label(frame, state="disabled", justify="center")
        self.__head.pack(padx=8, pady=4)

        Separator(frame).pack(side="top", fill="x", pady=2)

        self.__content = Label(frame, state="disabled", justify="left")
        self.__content.pack(padx=8, pady=4)

    def set_head(self, text: str):
        self.__head.config(text=text, state="normal")

    def set_content(self, text: str):
        self.__content.config(text=text, state="normal")

    def show(self, e: Event):
        offset = 5

        x = e.x_root + offset
        y = e.y_root + offset
        self.__popup.geometry(f"+{x}+{y}")
        self.__popup.deiconify()
        self.__popup.lift()  # pyright: ignore[reportUnknownMemberType]

    def hide(self, e: Event):
        if self.__popup and self.__popup.winfo_exists():
            self.__popup.withdraw()

    def cleanup(self, e: Event):
        if self.__popup and self.__popup.winfo_exists() and e.widget == self.__master:
            self.__popup.destroy()
