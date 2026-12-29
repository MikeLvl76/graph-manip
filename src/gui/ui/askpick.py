from tkinter import Label, Misc, StringVar, Toplevel, ttk

__all__ = ["ask_multiple_pick_value", "ask_pick_value"]


def ask_pick_value(
    parent: Misc,
    title: str,
    prompt: str,
    values: list[str],
) -> str | None:
    window = Toplevel(master=parent)
    window.title(title)
    window.transient(parent)  # pyright: ignore[reportArgumentType, reportCallIssue]
    window.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

    Label(window, text=prompt).pack(
        padx=20,
        pady=(10, 5),
    )

    variable = StringVar(master=window)

    combo = ttk.Combobox(
        window,
        textvariable=variable,
        values=values,
        state="readonly",
    )
    combo.pack(padx=20, pady=(0, 15))

    result: str | None = None

    def on_ok() -> None:
        nonlocal result

        value = variable.get()

        if not value:
            return

        result = value
        window.destroy()

    def on_cancel() -> None:
        window.destroy()

    buttons = ttk.Frame(window)
    buttons.pack(fill="x", padx=20, pady=10)

    ttk.Button(
        buttons,
        text="Cancel",
        command=on_cancel,
    ).pack(side="right", padx=(5, 0))

    ttk.Button(
        buttons,
        text="OK",
        command=on_ok,
    ).pack(side="right")

    window.protocol("WM_DELETE_WINDOW", on_cancel)

    window.wait_visibility()
    window.grab_set()
    combo.focus_set()
    window.wait_window()

    return result


def ask_multiple_pick_value(
    parent: Misc,
    title: str,
    *selections: tuple[str, list[str]],
) -> tuple[str, ...]:

    window = Toplevel(master=parent)
    window.title(title)
    window.transient(parent)  # pyright: ignore[reportArgumentType, reportCallIssue]
    window.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

    variables: list[StringVar] = []

    for prompt, values in selections:
        variable = StringVar(master=window)
        variables.append(variable)

        Label(window, text=prompt).pack(
            padx=20,
            pady=(10, 5),
        )

        combo = ttk.Combobox(
            window,
            textvariable=variable,
            values=values,
            state="readonly",
        )
        combo.pack(padx=20, pady=(0, 15))

    result: tuple[str, ...] = ()

    def on_ok() -> None:
        nonlocal result

        values = tuple(variable.get() for variable in variables)

        if not all(values):
            return

        result = values
        window.destroy()

    def on_cancel() -> None:
        window.destroy()

    buttons = ttk.Frame(window)
    buttons.pack(fill="x", padx=20, pady=10)

    ttk.Button(
        buttons,
        text="Cancel",
        command=on_cancel,
    ).pack(side="right", padx=(5, 0))

    ttk.Button(
        buttons,
        text="OK",
        command=on_ok,
    ).pack(side="right")

    window.protocol("WM_DELETE_WINDOW", on_cancel)

    window.wait_visibility()
    window.grab_set()
    window.wait_window()

    return result
