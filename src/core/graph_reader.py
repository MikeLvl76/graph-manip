from src.core.graph import Graph
from src.core.node import Node


def read_graph(statements: list[str]) -> Graph | None:
    graph: Graph | None = None

    if len(statements) == 0:
        return graph

    if statements[0].lstrip().startswith("GRAPH"):
        graph = Graph()

    if graph is None:
        return graph

    node_count = 0
    for statement in statements[1:]:
        if statement.startswith("ADD NODE"):
            graph.add_node(Node())
            node_count += 1

        if statement.startswith("ADD EDGE"):
            if node_count < 2:
                return None

            nodes = list(graph.get_nodes())
            for i in range(1, len(nodes)):
                prev = nodes[i - 1]
                curr = nodes[i]

                edge = graph.connect_nodes(prev, curr)

                if edge is not None:
                    graph.add_edge(edge)

        if "GRAPH" in statement:
            return None

    return graph
