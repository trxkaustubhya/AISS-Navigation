import pickle
import networkx as nx

print("Loading merged graph...")
G = pickle.load(open("data/nav_graph_texas.gpickle", "rb"))

components = list(nx.connected_components(G))
components.sort(key=len, reverse=True)

main = components[0]

print("\nMain component size:", len(main))
print("Total components:", len(components))

# newest node
test_node = max(G.nodes)

print("\nTesting node:", test_node)

if test_node in main:
    print("✅ New tile node IS inside the main component!")
else:
    print("❌ New tile node is NOT in main component")

    for i, comp in enumerate(components[:10]):
        if test_node in comp:
            print("Belongs to component:", i)
            print("Component size:", len(comp))
            break

print("\nTop 5 component sizes:")
print([len(c) for c in components[:5]])
