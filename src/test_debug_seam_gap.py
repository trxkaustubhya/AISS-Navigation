import pickle
from scipy.spatial import cKDTree
import numpy as np

G1 = pickle.load(open("data/tiles/tile_louisiana.gpickle","rb"))
G2 = pickle.load(open("data/tiles/tile_texas.gpickle","rb"))

coords1 = np.array([(G1.nodes[n]["x"], G1.nodes[n]["y"]) for n in G1.nodes])
coords2 = np.array([(G2.nodes[n]["x"], G2.nodes[n]["y"]) for n in G2.nodes])

tree = cKDTree(coords2)

min_dist = 1e9
for x,y in coords1[::50]:
    d,_ = tree.query((x,y),k=1)
    min_dist = min(min_dist,d)

print("🔥 Minimum distance Louisiana → Texas nodes:", min_dist/1000,"km")
