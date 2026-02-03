# app2.py
from flask import Flask, render_template, jsonify, request
import json
from pathlib import Path
from pyproj import Transformer

# ✅ NEW route solver + graph
from route_solver2 import compute_route_lonlat
from snap_to_graph2 import G, snap_to_graph

# ----------------------------------------------------
# Absolute project paths
# ----------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

print("✅ DATA DIR:", DATA_DIR)

# ----------------------------------------------------
# Flask App
# ----------------------------------------------------
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)

# ----------------------------------------------------
# Load display layers
# ----------------------------------------------------
NAV_FILE = DATA_DIR / "navigable_water_ll.geojson"
CORR_FILE = DATA_DIR / "corridors.geojson"

with open(NAV_FILE) as f:
    NAV_WATER = json.load(f)

with open(CORR_FILE) as f:
    CORRIDORS = json.load(f)

# CRS Transformer (Graph → Leaflet)
to_ll = Transformer.from_crs(
    "EPSG:3857",
    "EPSG:4326",
    always_xy=True
)

# ====================================================
# ROUTES
# ====================================================

@app.route("/")
def index():
    return render_template("index2.html")


@app.route("/navigable_water")
def navigable_water():
    return jsonify(NAV_WATER)


@app.route("/valid_region_texas")
def valid_region_texas():
    file = DATA_DIR / "valid_region_texas.geojson"
    with open(file) as f:
        return jsonify(json.load(f))


@app.route("/valid_region_texas_v2")
def valid_region_texas_v2():
    file = DATA_DIR / "valid_region_texas_v2.geojson"
    with open(file) as f:
        return jsonify(json.load(f))


@app.route("/bridge_edges")
def bridge_edges():
    file = DATA_DIR / "bridge_edges.geojson"
    if not file.exists():
        return jsonify({"error": "bridge_edges.geojson not found"}), 404
    with open(file) as f:
        return jsonify(json.load(f))


@app.route("/corridors")
def corridors():
    return jsonify(CORRIDORS)


@app.route("/graph_nodes_v2")
def graph_nodes_v2():
    sample = list(G.nodes)[::200]
    coords = []
    for n in sample:
        x = G.nodes[n]["x"]
        y = G.nodes[n]["y"]
        lon, lat = to_ll.transform(x, y)
        coords.append([lon, lat])
    return jsonify({
        "type": "FeatureCollection",
        "features": [
            {"type": "Feature", "geometry": {"type": "Point", "coordinates": c}}
            for c in coords
        ]
    })


# ----------------------------------------------------
# Main Routing Endpoint
# ----------------------------------------------------
@app.route("/route", methods=["POST"])
def route():
    data = request.get_json()

    start = tuple(data["start"])   # (lon, lat)
    end   = tuple(data["end"])

    print("\n==============================")
    print("📍 RAW Start click:", start)
    print("📍 RAW End click:", end)

    # --------------------------------------------
    # ✅ SNAP start/end to nearest graph node
    # --------------------------------------------
    s_node, s_dist = snap_to_graph(*start)
    e_node, e_dist = snap_to_graph(*end)

    print("✅ Snapped Start Node:", s_node, "dist =", round(s_dist, 2), "m")
    print("✅ Snapped End Node:", e_node, "dist =", round(e_dist, 2), "m")

    # --------------------------------------------
    # Reject clicks too far from routing water
    # (increase threshold while testing; set to 50 km here)
    # --------------------------------------------
    SNAP_THRESHOLD_M = 50_000  # 50 km
    if s_dist > SNAP_THRESHOLD_M or e_dist > SNAP_THRESHOLD_M:
        return jsonify({
            "error": "Clicked too far from routing coverage",
            "snap_start_m": s_dist,
            "snap_end_m": e_dist
        }), 400

    # --------------------------------------------
    # Compute route between snapped nodes
    # --------------------------------------------
    # compute_route_lonlat accepts either node ids or lon/lat; pass node ids to be explicit
    path = compute_route_lonlat(int(s_node), int(e_node))

    if path is None or len(path) < 2:
        return jsonify({"error": "No valid route found"}), 400

    # --------------------------------------------
    # Convert graph path → lon/lat GeoJSON
    # --------------------------------------------
    coords = []
    for node in path:
        x = G.nodes[node]["x"]
        y = G.nodes[node]["y"]
        lon, lat = to_ll.transform(x, y)
        coords.append([lon, lat])

    return jsonify({
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {
                "nodes": len(path),
                "snap_start_dist_m": float(s_dist),
                "snap_end_dist_m": float(e_dist)
            },
            "geometry": {
                "type": "LineString",
                "coordinates": coords
            }
        }]
    })


# ----------------------------------------------------
# Run Server
# ----------------------------------------------------
if __name__ == "__main__":
    print("\n🚀 NEW Flask server running on http://127.0.0.1:5001")
    app.run(debug=True, port=5001)
