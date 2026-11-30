
import heapq

via = {}

def ucs(graph, start, goal):
    visited = set()

    dist = {start: 0}
    via[start] = None

    pq = [(0, start)]

    while pq:
        cost, node = heapq.heappop(pq)

        if node in visited:
            continue

        visited.add(node)

        if node == goal:
            return cost

        for neighbor, weight in graph[node]:
            new_cost = cost + weight

            if neighbor not in visited and (
                neighbor not in dist or new_cost < dist[neighbor]
            ):
                dist[neighbor] = new_cost
                via[neighbor] = node

                heapq.heappush(
                    pq,
                    (new_cost, neighbor)
                )

    return -1


def main():
    graph = {
        0: [(1, 2), (2, 5), (3, 1)],
        1: [(4, 7), (5, 3)],
        2: [(5, 2), (6, 4)],
        3: [(2, 2), (5, 8)],
        4: [(7, 1)],
        5: [(7, 5), (6, 1)],
        6: [(7, 2)],
        7: []
    }

    start = 0
    goal = 7

    cost = ucs(graph, start, goal)

    print(f"Minimum cost from {start} to {goal}: {cost}")

    for node in via:
        if node != start:
            print(f"Node {node} reached via {via[node]}")

    path = []
    node = goal

    while node != start:
        path.append(node)
        node = via[node]

    path.append(start)
    path.reverse()

    print("Path:", path)


if __name__ == "__main__":
    main()

