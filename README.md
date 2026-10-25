# Smart City Traffic Management and Route Optimization System

Educational DAA Lab capstone prototype for modeling a city road network as a weighted graph.

## Features
- Road network visualization, adjacency list, adjacency matrix
- Dijkstra shortest-path route planning
- Bellman-Ford traffic/congestion simulation
- BFS and DFS traversal
- Prim and Kruskal minimum spanning trees
- Local performance experiments for 10, 25, 50, and 100 nodes

## Setup
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Notes
- This is an educational prototype, not a live traffic system.
- Road costs are illustrative.
- Run the performance benchmark on your own computer and record the actual results.
- Add genuine screenshots to `screenshots/` after running the app.
- Review and understand every module; adapt it to your instructor's requirements.
