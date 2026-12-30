from dataclasses import dataclass
from typing import ClassVar


@dataclass
class WidgetState:
    zoom_factor: float = 1.0
    line_id: int = -1
    focused_item: int | None = None
    context_menu_node_id: str | None = None
    context_menu_edge_id: str | None = None

    node_positions: ClassVar[dict[str, tuple[float, float]]] = {}
    edge_items: ClassVar[dict[str, int]] = {}
    direction_items: ClassVar[dict[str, int]] = {}
    weight_label_items: ClassVar[dict[str, int]] = {}

    dragged_node_tag: str | None = None
    last_mouse_position: tuple[int, int] | None = None

    edge_connectors: ClassVar[dict[str, tuple[int, int]]] = {}
    edge_source_connector: int | None = None
    edge_source_id: str | None = None
    is_focused_on_edge = False
