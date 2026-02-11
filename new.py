import numpy as np
import matplotlib.pyplot as plt
import heapq
import math
import json
from osgeo import ogr
ogr.UseExceptions()

from shapely.geometry import shape, Point
from shapely.ops import unary_union, transform
from shapely.prepared import prep
from pyproj import Transformer
 
# ==========================
# USER PARAMETERS
# ==========================
ENC_FILE = "/Users/kaustubhyashukla/Documents/marine_nav/data/enc/US5CA51M/US5CA51M.000"
GRID_RES = 200  # meters (ship-safe resolution)
 
# ==========================
# LOAD LAND FROM ENC
# ==========================
def load_land(enc_file):
    ds = ogr.Open(enc_file)
    layer = ds.GetLayerByName("LNDARE")

    if layer is None:
        raise Exception("LNDARE layer not found in ENC file!")

    land = []

    for feature in layer:
        geom = feature.GetGeometryRef()
        if geom is None:
            continue

        geojson = json.loads(geom.ExportToJson())
        land.append(shape(geojson))

    return unary_union(land)
 
# ==========================
# COORDINATE TRANSFORM
# ==========================
transformer = Transformer.from_crs(
    "EPSG:4326", "EPSG:32610", always_xy=True
)
 
def project(geom):
    return transform(lambda x, y: transformer.transform(x, y), geom)
 
# ==========================
# GRID & COST MAP
# ==========================
def create_grid(bounds):
    minx, miny, maxx, maxy = bounds
    xs = np.arange(minx, maxx, GRID_RES)
    ys = np.arange(miny, maxy, GRID_RES)
    return xs, ys
 
def build_cost_map(xs, ys, land):
    cost = np.ones((len(xs), len(ys)))

    print("Preparing land geometry...")
    land_prepared = prep(land)

    for i, x in enumerate(xs):
        if i % 50 == 0:
            print(f"Row {i}/{len(xs)}")

        for j, y in enumerate(ys):
            if land_prepared.contains(Point(x, y)):
                cost[i, j] = np.inf

    return cost
 
# ==========================
# A* PATH PLANNER
# ==========================
def astar(cost, start, goal):
    sx, sy = start
    gx, gy = goal
 
    open_set = [(0, sx, sy)]
    came_from = {}
    g_score = {(sx, sy): 0}
 
    moves = [(-1,0),(1,0),(0,-1),(0,1),
             (-1,-1),(1,1),(1,-1),(-1,1)]
 
    while open_set:
        _, x, y = heapq.heappop(open_set)
 
        if (x, y) == (gx, gy):
            path = []
            while (x, y) in came_from:
                path.append((x, y))
                x, y = came_from[(x, y)]
            return path[::-1]
 
        for dx, dy in moves:
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0 or nx >= cost.shape[0] or ny >= cost.shape[1]:
                continue
            if cost[nx, ny] == np.inf:
                continue
 
            ng = g_score[(x, y)] + cost[nx, ny] + math.hypot(dx, dy)
 
            if (nx, ny) not in g_score or ng < g_score[(nx, ny)]:
                g_score[(nx, ny)] = ng
                f = ng + math.hypot(gx - nx, gy - ny)
                heapq.heappush(open_set, (f, nx, ny))
                came_from[(nx, ny)] = (x, y)
 
    return None
 
# ==========================
# GUI CLICK HANDLER
# ==========================
clicks = []
 
def onclick(event):
    if event.xdata is None or event.ydata is None:
        return
 
    clicks.append((event.xdata, event.ydata))
    plt.scatter(event.xdata, event.ydata, c='red', s=60)
    plt.draw()
 
    if len(clicks) == 2:
        compute_route()
 
def compute_route():
    sx = int((clicks[0][0] - xs[0]) / GRID_RES)
    sy = int((clicks[0][1] - ys[0]) / GRID_RES)

    gx = int((clicks[1][0] - xs[0]) / GRID_RES)
    gy = int((clicks[1][1] - ys[0]) / GRID_RES)

    path = astar(cost_map, (sx, sy), (gx, gy))

    if path is None:
        print("No safe route found!")
        return

    px = [xs[p[0]] for p in path]
    py = [ys[p[1]] for p in path]

    plt.plot(px, py, 'b', linewidth=2)
    plt.draw()

 
# ==========================
# MAIN
# ==========================
print("Loading ENC...")
land = load_land(ENC_FILE)
land = project(land)
 
print("Building grid...")
xs, ys = create_grid(land.bounds)
cost_map = build_cost_map(xs, ys, land)
 
print("Launching GUI...")
fig, ax = plt.subplots(figsize=(10, 10))
ax.set_aspect('equal')
 
if land.geom_type == "Polygon":
    polygons = [land]
elif land.geom_type == "MultiPolygon":
    polygons = list(land.geoms)
else:
    polygons = []

for poly in polygons:
    x, y = poly.exterior.xy
    ax.fill(x, y, color="saddlebrown")

 
plt.title("Click START point, then END point")
cid = fig.canvas.mpl_connect('button_press_event', onclick)
plt.show()