# route_solver2.py
import networkx as nx
from snap_to_graph2 import G, snap_to_graph

def compute_route_lonlat(start, end):
    """
    Flexible route solver.

    start/end may be:
      - node id (int), or
      - (lon, lat) tuple

    Returns:
      list of node ids (path) or [] if no path.
    """

    # Determine start node
    if isinstance(start, int):
        s_node = start
    else:
        s_node, s_dist = snap_to_graph(*start)

    # Determine end node
    if isinstance(end, int):
        e_node = end
    else:
        e_node, e_dist = snap_to_graph(*end)

    print("📍 Routing from node", s_node, "to", e_node)

    if s_node == e_node:
        # same snapped node (degenerate)
        print("⚠️ Start and end snapped to same node.")
        return [s_node]

    # Try an efficient numeric shortest path (bidirectional dijkstra)
    try:
        length, path = nx.bidirectional_dijkstra(G, s_node, e_node, weight="weight")
        print("✅ Route found (dijkstra). nodes:", len(path), "distance:", length)
        return path
    except (nx.NetworkXNoPath, nx.NodeNotFound) as e:
        print("⚠️ bidirectional_dijkstra failed:", e)

    # Fallback: unweighted shortest path (may be slower / incorrect for distances)
    try:
        path = nx.shortest_path(G, s_node, e_node)
        print("✅ Route found (unweighted). nodes:", len(path))
        return path
    except nx.NetworkXNoPath:
        print("❌ No path found")
        return []
    except Exception as e:
        print("❌ Unexpected error finding path:", e)
        return []
