
import heapq

via = {}

def astar(graph, start, goal, hn):
    visited = set()

    dist = {start: 0}
    via[start] = None

    # (f(n), g(n), node)
    pq = [(hn[start], 0, start)]

    while pq:
        f, cost, node = heapq.heappop(pq)

        if node in visited:
            continue

        visited.add(node)

        if node == goal:
            return cost

        for neighbor, weight in graph[node]:
            new_cost = cost + weight

            if neighbor not in dist or new_cost < dist[neighbor]:
                dist[neighbor] = new_cost
                via[neighbor] = node

                new_f = new_cost + hn[neighbor]

                heapq.heappush(
                    pq,
                    (new_f, new_cost, neighbor)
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

    hn = {
        0: 5,
        1: 3,
        2: 2,
        3: 4,
        4: 1,
        5: 2,
        6: 1,
        7: 0
    }

    cost = astar(graph, start, goal, hn)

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

