"""Bellman-Ford shortest paths and traffic congestion simulation."""

def bellman_ford(graph, source, destination):
    """graph: {node: {neighbor: weight}}. Returns (path, cost, trace, negative_cycle)."""
    if source not in graph or destination not in graph:
        raise ValueError("Source and destination must exist in the graph.")
    edges = [(u, v, w) for u, neighbors in graph.items() for v, w in neighbors.items()]
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    trace = []
    for iteration in range(max(0, len(graph) - 1)):
        changed = False
        for u, v, w in edges:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                trace.append({"iteration": iteration + 1, "edge": f"{u} → {v}", "distance": dist[v]})
                changed = True
        if not changed:
            break
    negative_cycle = any(
        dist[u] != float("inf") and dist[u] + w < dist[v] for u, v, w in edges
    )
    if negative_cycle:
        return [], float("-inf"), trace, True
    if dist[destination] == float("inf"):
        return [], float("inf"), trace, False
    path, node = [], destination
    while node is not None:
        path.append(node)
        node = prev[node]
    return path[::-1], dist[destination], trace, False

def set_road_weight(graph, u, v, new_weight, bidirectional=True):
    """Update a road weight in-place, optionally updating the reverse direction too."""
    if new_weight < 0:
        raise ValueError("Traffic travel costs must be non-negative.")
    if u not in graph or v not in graph[u]:
        raise ValueError("Road does not exist.")
    graph[u][v] = float(new_weight)
    if bidirectional and v in graph and u in graph[v]:
        graph[v][u] = float(new_weight)
