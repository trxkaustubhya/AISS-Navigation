# route_solver.py
import pickle
import networkx as nx
from snap_to_graph import snap_lonlat_to_node

GRAPH_FILE = "../data/nav_graph.gpickle"

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

def compute_route_lonlat(start_ll, end_ll):
    """
    start_ll, end_ll = (lon, lat)
    returns list of node IDs
    """
    start_node = snap_lonlat_to_node(*start_ll)
    end_node = snap_lonlat_to_node(*end_ll)

    if not nx.has_path(G, start_node, end_node):
        raise RuntimeError("No navigable route between points")

    path = nx.astar_path(G, start_node, end_node, weight="weight")
    return path
