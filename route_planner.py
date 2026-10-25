"""Shortest-path routines for the Smart City Traffic System."""
import heapq

def dijkstra(graph, source, destination):
    """Return (path, cost, trace). graph is {node: {neighbor: nonnegative_weight}}."""
    if source not in graph or destination not in graph:
        raise ValueError("Source and destination must exist in the graph.")
    for u, edges in graph.items():
        for v, w in edges.items():
            if w < 0:
                raise ValueError("Dijkstra requires non-negative edge weights.")
    dist = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    dist[source] = 0
    pq = [(0, source)]
    trace = []
    while pq:
        cost, u = heapq.heappop(pq)
        if cost != dist[u]:
            continue
        trace.append({"visited": u, "distance": cost})
        if u == destination:
            break
        for v, weight in graph[u].items():
            candidate = cost + weight
            if candidate < dist[v]:
                dist[v] = candidate
                previous[v] = u
                heapq.heappush(pq, (candidate, v))
                trace.append({"relaxed_edge": f"{u} → {v}", "new_distance": candidate})
    if dist[destination] == float("inf"):
        return [], float("inf"), trace
    path, node = [], destination
    while node is not None:
        path.append(node)
        node = previous[node]
    return path[::-1], dist[destination], trace
