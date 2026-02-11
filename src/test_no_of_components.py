import pickle
import networkx as nx

G = pickle.load(open("data/nav_graph_texas.gpickle", "rb"))
print("Connected components:", nx.number_connected_components(G))