from src.core.graph import Graph


def write_graph(graph: Graph) -> str:
    statements: list[str] = ["GRAPH"]

    connected_nodes_id: list[str] = []

    for edge in graph.get_edges():
        source = edge.get_source_id()
        dest = edge.get_dest_id()

        connected_nodes_id.extend([source, dest])

        statements.extend(["ADD NODE", "ADD NODE", "ADD EDGE"])

    if len(connected_nodes_id) < len(graph.get_nodes()):
        for node in graph.get_nodes():
            if node.get_id() not in connected_nodes_id:
                statements.append("ADD NODE")

    return "\n".join(statements)
