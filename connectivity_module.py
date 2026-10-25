"""Breadth-first and depth-first traversal."""
from collections import deque

def bfs(graph, start):
    if start not in graph:
        raise ValueError("Starting intersection does not exist.")
    visited, order = {start}, []
    queue = deque([start])
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            if v not in visited:
                visited.add(v)
                queue.append(v)
    return order

def dfs(graph, start):
    if start not in graph:
        raise ValueError("Starting intersection does not exist.")
    visited, order, stack = set(), [], [start]
    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        order.append(u)
        # Reverse sorted neighbors to make traversal repeatable.
        stack.extend(sorted((v for v in graph[u] if v not in visited), reverse=True))
    return order
