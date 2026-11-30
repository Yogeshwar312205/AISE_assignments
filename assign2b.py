def bfs(graph, start, target):
    queue = [start]
    visited = {start}
    parent = {start: None}

    front = 0

    while front < len(queue):
        node = queue[front]
        front += 1

        if node == target:
            break

        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = node
                queue.append(neighbor)

    if target not in visited:
        return []

    path = []
    curr = target

    while curr is not None:
        path.append(curr)
        curr = parent[curr]

    path.reverse()

    return path


graph = {
    0: [1, 2],
    1: [0, 3],
    2: [0, 4],
    3: [1, 5],
    4: [2, 5],
    5: [3, 4]
}

print(bfs(graph, 0, 5))