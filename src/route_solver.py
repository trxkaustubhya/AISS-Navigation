import networkx as nx
import math

# ✅ Correct import (NO src.)
from snap_to_graph import snap_lonlat_to_node, G


# -----------------------------
# A* heuristic (straight-line distance)
# -----------------------------
def heuristic(a, b):
    x1, y1 = G.nodes[a]["x"], G.nodes[a]["y"]
    x2, y2 = G.nodes[b]["x"], G.nodes[b]["y"]
    return math.hypot(x2 - x1, y2 - y1)


# -----------------------------
# Main Route Function
# -----------------------------
def compute_route_lonlat(start_ll, end_ll):

    # Snap clicks → nearest graph nodes
    start_node = snap_lonlat_to_node(*start_ll)
    end_node   = snap_lonlat_to_node(*end_ll)

    # If disconnected, return empty
    if not nx.has_path(G, start_node, end_node):
        return []

    # Compute shortest path using A*
    return nx.astar_path(
        G,
        start_node,
        end_node,
        heuristic=heuristic,
        weight="weight"
    )
