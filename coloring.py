
graph = []

def add_edge(u, v, bidir=True):
    graph[u].append(v)

    if bidir:
        graph[v].append(u)


def check(node, c, col):
    for neigh in graph[node]:
        if col[neigh] == c:
            return False

    return True


def isColor(node, c, col):

    if node == len(graph):
        return True

    for color in range(1, c + 1):

        if check(node, color, col):
            col[node] = color

            if isColor(node + 1, c, col):
                return True

            col[node] = 0

    return False


def main():
    global graph

    n, e = map(int, input().split())

    graph = [[] for _ in range(n)]

    for _ in range(e):
        a, b = map(int, input().split())
        add_edge(a, b)

    for i in range(1, 10**8):

        col = [0] * n

        if isColor(0, i, col):
            print("res:", *col)
            print("Minimum:", i)
            break


if __name__ == "__main__":
    main() 
