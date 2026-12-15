from core import Graph, Node

if __name__ == "__main__":
    graph = Graph()
    n1, n2, n3 = Node("#1"), Node("#2"), Node("#3")
    graph.add_nodes(n1, n2, n3)
    graph.connect(n1, n2, "left")
    graph.connect(n2, n3, "right")
    graph.connect(n1, n3, "right")

    print(graph)
