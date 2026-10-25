"""Streamlit interface for the Smart City Traffic Management System."""
import copy
import time
import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from route_planner import dijkstra
from traffic_analysis import bellman_ford, set_road_weight
from connectivity_module import bfs, dfs
from mst_planner import prim, kruskal

st.set_page_config(page_title="Smart City Traffic System", page_icon="🚦", layout="wide")
st.title("🚦 Smart City Traffic Management & Route Optimization")
st.caption("Educational prototype using graph algorithms. Costs are illustrative, not live traffic data.")

DEFAULT_EDGES = [
    ("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5),
    ("C", "D", 8), ("C", "E", 10), ("D", "E", 2), ("D", "F", 6), ("E", "F", 3)
]
if "edges" not in st.session_state:
    st.session_state.edges = DEFAULT_EDGES.copy()

def make_graph(edges):
    graph = {}
    for u, v, w in edges:
        graph.setdefault(u, {})
        graph.setdefault(v, {})
        graph[u][v] = float(w)
        graph[v][u] = float(w)
    return graph

def draw_graph(graph, highlighted=None, title="Road network"):
    highlighted = set(tuple(sorted(e[:2])) for e in (highlighted or []))
    G = nx.Graph()
    for u, neighbors in graph.items():
        for v, w in neighbors.items():
            if not G.has_edge(u, v):
                G.add_edge(u, v, weight=w)
    pos = nx.spring_layout(G, seed=7)
    edge_colors = ["crimson" if tuple(sorted((u, v))) in highlighted else "gray" for u, v in G.edges()]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    nx.draw_networkx(G, pos, ax=ax, with_labels=True, node_color="#b8d9f4",
                     edge_color=edge_colors, node_size=1000, font_size=10)
    nx.draw_networkx_edge_labels(G, pos, edge_labels={(u, v): d["weight"] for u,v,d in G.edges(data=True)}, ax=ax)
    ax.set_title(title)
    ax.axis("off")
    st.pyplot(fig)
    plt.close(fig)

graph = make_graph(st.session_state.edges)
tabs = st.tabs(["Road Network", "Shortest Route", "Traffic Analysis", "BFS / DFS", "MST Planning", "Performance"])

with tabs[0]:
    st.subheader("Road network modeling")
    st.write("Intersections are nodes; road travel costs are undirected weighted edges.")
    draw_graph(graph)
    c1, c2, c3 = st.columns(3)
    with c1:
        new_node = st.text_input("New intersection name", key="new_node").strip()
        if st.button("Add intersection"):
            if new_node and new_node not in graph:
                st.session_state.edges.append((new_node, new_node, 0))
                st.success("Intersection added. Note: a self-loop is used to retain an isolated node in this prototype.")
                st.rerun()
            else:
                st.warning("Enter a unique, non-empty name.")
    with c2:
        u = st.selectbox("Road start", list(graph), key="road_u")
        v = st.selectbox("Road end", list(graph), key="road_v")
    with c3:
        w = st.number_input("Travel cost", min_value=0.0, value=1.0, step=1.0, key="road_w")
        if st.button("Add / update road"):
            if u != v:
                st.session_state.edges = [e for e in st.session_state.edges if set(e[:2]) != {u, v}]
                st.session_state.edges.append((u, v, float(w)))
                st.rerun()
            else:
                st.warning("Choose two different intersections.")
    st.markdown("**Adjacency list**")
    st.code("\n".join(f"{n}: {dict(sorted(neighbors.items()))}" for n, neighbors in sorted(graph.items())))
    st.markdown("**Adjacency matrix**")
    nodes = sorted(graph)
    matrix = pd.DataFrame(index=nodes, columns=nodes, data=0.0)
    for n, neighbors in graph.items():
        for m, weight in neighbors.items():
            if n != m:
                matrix.loc[n, m] = weight
    st.dataframe(matrix)

with tabs[1]:
    st.subheader("Dijkstra shortest route")
    nodes = list(graph)
    source = st.selectbox("Source", nodes, key="d_source")
    destination = st.selectbox("Destination", nodes, index=min(5, len(nodes)-1), key="d_destination")
    if st.button("Calculate shortest route"):
        path, cost, trace = dijkstra(graph, source, destination)
        if path:
            st.success(f"Route: {' → '.join(path)} | Total travel cost: {cost:g}")
            st.dataframe(pd.DataFrame(trace))
            draw_graph(graph, [(path[i], path[i+1]) for i in range(len(path)-1)], "Dijkstra route (red roads)")
        else:
            st.warning("Destination is unreachable from the selected source.")

with tabs[2]:
    st.subheader("Congestion simulation with Bellman-Ford")
    edge_options = [(u, v, w) for u, v, w in st.session_state.edges if u != v]
    labels = [f"{u} ↔ {v} (cost {w})" for u,v,w in edge_options]
    if edge_options:
        idx = st.selectbox("Road to congest", range(len(edge_options)), format_func=lambda i: labels[i])
        multiplier = st.slider("Congestion multiplier", 1.0, 10.0, 3.0, 0.5)
        src = st.selectbox("Trip source", list(graph), key="bf_source")
        dst = st.selectbox("Trip destination", list(graph), index=min(5, len(graph)-1), key="bf_dest")
        if st.button("Compare route before and after congestion"):
            original = copy.deepcopy(graph)
            u, v, w = edge_options[idx]
            congested = copy.deepcopy(graph)
            set_road_weight(congested, u, v, w * multiplier, True)
            old_path, old_cost, _, _ = bellman_ford(original, src, dst)
            new_path, new_cost, trace, cycle = bellman_ford(congested, src, dst)
            if cycle:
                st.error("Negative cycle detected.")
            else:
                st.write(f"Original: {' → '.join(old_path) if old_path else 'unreachable'} (cost {old_cost:g})")
                st.write(f"After congestion: {' → '.join(new_path) if new_path else 'unreachable'} (cost {new_cost:g})")
                st.metric("Change in cost", f"{new_cost-old_cost:g}" if old_path and new_path else "N/A")
                st.dataframe(pd.DataFrame(trace))
                draw_graph(congested, [(new_path[i], new_path[i+1]) for i in range(len(new_path)-1)], "Route after congestion")
            st.caption("The change is simulated in this calculation; the base network is not permanently changed.")
    else:
        st.info("Add a road first.")

with tabs[3]:
    st.subheader("Network connectivity")
    start = st.selectbox("Starting intersection", list(graph), key="traversal_start")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Run BFS"):
            st.write("BFS order:", " → ".join(bfs(graph, start)))
    with c2:
        if st.button("Run DFS"):
            st.write("DFS order:", " → ".join(dfs(graph, start)))

with tabs[4]:
    st.subheader("Minimum spanning tree")
    try:
        p_edges, p_cost = prim(graph)
        k_edges, k_cost = kruskal(graph)
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Prim's algorithm**")
            st.dataframe(pd.DataFrame(p_edges, columns=["Road from", "Road to", "Cost"]))
            st.metric("Total infrastructure cost", f"{p_cost:g}")
            draw_graph(graph, p_edges, "Prim MST (red roads)")
        with c2:
            st.write("**Kruskal's algorithm**")
            st.dataframe(pd.DataFrame(k_edges, columns=["Road from", "Road to", "Cost"]))
            st.metric("Total infrastructure cost", f"{k_cost:g}")
            draw_graph(graph, k_edges, "Kruskal MST (red roads)")
    except ValueError as exc:
        st.warning(str(exc))

with tabs[5]:
    st.subheader("Algorithm performance experiments")
    st.warning("Run this benchmark on your own machine. Times vary by hardware and are not universal.")
    sizes = st.multiselect("Synthetic graph sizes", [10, 25, 50, 100], default=[10,25,50,100])
    if st.button("Run local benchmark"):
        rows = []
        for n in sizes:
            G = nx.gnm_random_graph(n, min(n*(n-1)//2, n*3), seed=100+n)
            for u, v in G.edges():
                G[u][v]["weight"] = float((u+v) % 9 + 1)
            adj = {str(i): {} for i in G.nodes()}
            for u, v, d in G.edges(data=True):
                adj[str(u)][str(v)] = d["weight"]
                adj[str(v)][str(u)] = d["weight"]
            start_node = "0"
            for name, fn in [("BFS", bfs), ("DFS", dfs)]:
                t0 = time.perf_counter(); fn(adj, start_node); elapsed = time.perf_counter()-t0
                rows.append({"nodes":n, "edges":G.number_of_edges(), "algorithm":name, "seconds":elapsed})
            # Connected graphs ensure comparable shortest path and MST tests.
            C = nx.random_labeled_tree(n, seed=200+n)
            for u, v in C.edges():
                C[u][v]["weight"] = float((u+v) % 9 + 1)
            for u, v, d in G.edges(data=True):
                if not C.has_edge(u,v):
                    C.add_edge(u,v,weight=d["weight"])
            adjc = {str(i): {} for i in C.nodes()}
            for u,v,d in C.edges(data=True):
                adjc[str(u)][str(v)] = d["weight"]; adjc[str(v)][str(u)] = d["weight"]
            for name, fn in [("Dijkstra", lambda g: dijkstra(g,"0",str(n-1))),
                             ("Bellman-Ford", lambda g: bellman_ford(g,"0",str(n-1))[:3]),
                             ("Prim", prim), ("Kruskal", kruskal)]:
                t0=time.perf_counter(); fn(adjc); elapsed=time.perf_counter()-t0
                rows.append({"nodes":n,"edges":sum(len(x) for x in adjc.values())//2,"algorithm":name,"seconds":elapsed})
        st.dataframe(pd.DataFrame(rows))
        st.caption("These are measured local runtimes from this run; repeat runs and report methodology for a more reliable comparison.")
