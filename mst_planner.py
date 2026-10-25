"""Prim and Kruskal minimum-spanning-tree algorithms for undirected graphs."""
import heapq

def _undirected_edges(graph):
    edges = []
    seen = set()
    for u, neighbors in graph.items():
        for v, w in neighbors.items():
            key = frozenset((u, v))
            if u != v and key not in seen:
                seen.add(key)
                edges.append((float(w), u, v))
    return edges

def prim(graph, start=None):
    """Return (selected_edges, total_cost). Raises ValueError if graph is disconnected."""
    if not graph:
        return [], 0
    start = start or next(iter(graph))
    if start not in graph:
        raise ValueError("Starting intersection does not exist.")
    visited, selected, total = {start}, [], 0.0
    heap = [(float(w), start, v) for v, w in graph[start].items() if v != start]
    heapq.heapify(heap)
    while heap and len(visited) < len(graph):
        w, u, v = heapq.heappop(heap)
        if v in visited:
            continue
        visited.add(v)
        selected.append((u, v, w))
        total += w
        for nxt, weight in graph[v].items():
            if nxt not in visited:
                heapq.heappush(heap, (float(weight), v, nxt))
    if len(visited) != len(graph):
        raise ValueError("MST does not exist because the graph is disconnected.")
    return selected, total

def kruskal(graph):
    """Return (selected_edges, total_cost). Raises ValueError if graph is disconnected."""
    nodes = list(graph)
    parent = {n: n for n in nodes}
    rank = {n: 0 for n in nodes}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        if rank[ra] < rank[rb]:
            parent[ra] = rb
        elif rank[ra] > rank[rb]:
            parent[rb] = ra
        else:
            parent[rb] = ra
            rank[ra] += 1
        return True
    selected, total = [], 0.0
    for w, u, v in sorted(_undirected_edges(graph)):
        if union(u, v):
            selected.append((u, v, w))
            total += w
            if len(selected) == max(0, len(nodes) - 1):
                break
    if len(selected) != max(0, len(nodes) - 1):
        raise ValueError("MST does not exist because the graph is disconnected.")
    return selected, total
