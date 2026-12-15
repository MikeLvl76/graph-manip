from core import Edge, Graph, Node

if __name__ == "__main__":
    graph = Graph()
    n1 = Node("Node #1")
    n2 = Node("Node #2")
    edge = Edge(n1, n2, 0, "left")

    print(f"{n1}\n{n2}\n{edge}")
