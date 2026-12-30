from math import ceil
from tkinter import INSERT, WORD, Misc, Toplevel, scrolledtext


def modal(parent: Misc, title: str, content: str) -> None:
    window = Toplevel(master=parent)
    window.title(title)
    window.transient(parent)  # pyright: ignore[reportArgumentType, reportCallIssue]
    window.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

    padding = 16
    width = min(len(content), 60) + padding
    height = ceil(len(content) / 60) + padding

    st = scrolledtext.ScrolledText(
        window,
        width=width,
        height=height,
        wrap=WORD,
        background=window.cget("background"),
    )

    st.pack(pady=10, padx=10, fill="both")

    st.insert(INSERT, content)

    st.configure(state="disabled")

    window.wait_visibility()
    window.grab_set()
    window.wait_window()

    window.mainloop()
