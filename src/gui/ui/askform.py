from collections.abc import Sequence
from dataclasses import dataclass
from tkinter import (
    BooleanVar,
    Entry,
    Label,
    Misc,
    Spinbox,
    StringVar,
    Toplevel,
    messagebox,
    ttk,
)
from typing import Any

__all__ = ["FormField", "ask_form"]


@dataclass(frozen=True)
class FormField:
    name: str
    label: str
    kind: type
    default: Any = None
    choices: Sequence[Any] | None = None
    minimum: int | float | None = None
    maximum: int | float | None = None
    increment: float = 1.0


def ask_form(
    parent: Misc,
    title: str,
    *fields: FormField,
) -> dict[str, Any] | None:

    window = Toplevel(master=parent)
    window.title(title)
    window.resizable(False, False)
    window.transient(parent)  # pyright: ignore[reportArgumentType, reportCallIssue]
    window.attributes("-topmost", True)  # pyright: ignore[reportUnknownMemberType]

    variables: dict[str, StringVar | BooleanVar] = {}
    combos: dict[str, ttk.Combobox] = {}

    first_widget = None

    frame = ttk.Frame(window)
    frame.pack(fill="x", padx=20, pady=5)

    for index, field in enumerate(fields):
        Label(frame, text=field.label).grid(
            row=index, column=0, sticky="w", padx=(0, 5), pady=5
        )

        if field.kind is str:
            variable = StringVar(
                master=frame,
                value="" if field.default is None else str(field.default),
            )

            widget = Entry(
                frame,
                textvariable=variable,
            )

        elif field.kind in (int, float):
            default = field.default if field.default is not None else 0

            variable = StringVar(master=frame, value=str(default))

            widget = Spinbox(
                frame,
                textvariable=variable,
                from_=field.minimum if field.minimum is not None else -1e9,
                to=field.maximum if field.maximum is not None else 1e9,
                increment=field.increment,
            )

        elif field.kind is bool:
            variable = BooleanVar(
                master=frame,
                value=bool(field.default),
            )

            widget = ttk.Checkbutton(
                frame,
                variable=variable,
            )

        elif field.kind in (list, tuple, set):
            if not field.choices:
                messagebox.showerror(
                    parent=frame,
                    title="Missing value",
                    message=f"Field '{field.name}' requires at least one value",
                    icon="error",
                )
                window.destroy()
                return

            choices = tuple(field.choices)

            variable = StringVar(master=frame)

            widget = ttk.Combobox(
                frame,
                textvariable=variable,
                values=[str(choice) for choice in choices],
                state="readonly",
            )

            default_index = next(
                (
                    index
                    for index, choice in enumerate(choices)
                    if choice == field.default
                ),
                0,
            )

            widget.current(default_index)
            combos[field.name] = widget

        else:
            messagebox.showerror(
                parent=parent,
                title="Unsupporte field type",
                message=f"Unknown type '{field.kind}'",
                icon="error",
            )
            window.destroy()
            return

        variables[field.name] = variable

        widget.grid(
            row=index,
            column=1,
            sticky="ew",
            padx=(5, 0),
            pady=5,
        )

        if first_widget is None:
            first_widget = widget

    frame.columnconfigure(1, weight=1)
    result: dict[str, Any] | None = None

    def on_ok() -> None:
        nonlocal result

        values: dict[str, Any] = {}

        try:
            for field in fields:
                value: Any | None = None
                variable = variables[field.name]

                if field.kind in (list, tuple, set):
                    index = combos[field.name].current()

                    if index < 0:
                        raise ValueError(f"Please select a value for '{field.label}'.")

                    if field.choices is not None:
                        value = field.choices[index]

                else:
                    raw_value = variable.get()

                    if field.kind is int:
                        value = int(raw_value)

                    elif field.kind is float:
                        value = float(raw_value)

                    else:
                        value = raw_value

                if field.kind in (int, float):
                    if (
                        field.minimum is not None
                        and value is not None
                        and value < field.minimum
                    ):
                        raise ValueError(
                            f"{field.label} must be at least {field.minimum}."
                        )

                    if (
                        field.maximum is not None
                        and value is not None
                        and value > field.maximum
                    ):
                        raise ValueError(
                            f"{field.label} must not exceed {field.maximum}."
                        )

                values[field.name] = value

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                parent=window,
                title="Invalid input",
                message=str(error),
            )
            window.destroy()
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

    window.bind("<Return>", lambda _: on_ok())
    window.bind("<Escape>", lambda _: on_cancel())

    window.wait_visibility()
    window.grab_set()

    if first_widget is not None:
        first_widget.focus_set()

    window.wait_window()

    return result
