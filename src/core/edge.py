from src.core.abstract.abstract_edge import AbstractEdge


class Edge(AbstractEdge):
    def __init__(
        self,
        source_id: str,
        dest_id: str,
        directed: bool = False,
        weight: float = 0,
    ) -> None:
        super().__init__()
        self._label = None
        self._source_id = source_id
        self._dest_id = dest_id
        self._directed = directed
        self._weight = weight

    def __hash__(self) -> int:
        return hash(self._id)

    def __str__(self) -> str:
        source = f"({self._source_id})"
        dest = f"({self._dest_id})"

        return f"[{source} ========== {dest}]"
