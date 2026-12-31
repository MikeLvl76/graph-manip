from tkinter import Misc, ttk

from src.gui.ui.modal import modal
from src.gui.ui.toolbar import add_menu, add_sub_menu

__all__ = ["render_help_menu"]


def display_help_format(root: Misc):
    modal(
        root,
        "Help about File Format",
        """
        File content must contain a json object and must look like

        {
            "graph": {
                "nodes": [
                    {
                        "alias": "n1", // mandatory
                    },
                    {
                        "alias": "n2",
                        "label": "Node with label" // optional
                    }
                ],
                "edges": [
                    {
                        "source": "n1", // mandatory, refers to source node alias
                        "dest": "n2" // mandatory, refers to dest node alias
                    }
                ]
            }
        }
        
        "graph" key is mandatory and can be empty (e.g "graph": {})
        "nodes" and "edges" are arrays containing one or many objects
        "edges" values will have no effect if "nodes" key is missing
        """,
    )


def display_license(root: Misc) -> None:
    modal(
        root,
        "Help about File Format",
        """\
MIT License

Copyright (c) 2026 Mickael Louvel

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
        """,
    )


def render_help_menu(root: Misc, toolbar: ttk.Frame):
    help_menu = add_menu(toolbar, "Help", ("License", lambda: display_license(root)))

    add_sub_menu(
        help_menu,
        "File",
        ("Format", lambda: display_help_format(root)),
    )
