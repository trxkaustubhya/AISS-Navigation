from flask import Flask, render_template, jsonify, request
import json
from pathlib import Path
from pyproj import Transformer

from route_solver import compute_route_lonlat
from snap_to_graph import G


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
# Load display layers (Leaflet uses lon/lat)
# ----------------------------------------------------
NAV_FILE = DATA_DIR / "navigable_water_ll.geojson"
CORR_FILE = DATA_DIR / "corridors.geojson"

print("🌊 Loading NAV:", NAV_FILE)

with open(NAV_FILE) as f:
    NAV_WATER = json.load(f)

with open(CORR_FILE) as f:
    CORRIDORS = json.load(f)


# ----------------------------------------------------
# CRS Transformer (Graph = EPSG:3857 → Leaflet = EPSG:4326)
# ----------------------------------------------------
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
    return render_template("index.html")


@app.route("/navigable_water")
def navigable_water():
    return jsonify(NAV_WATER)


# ----------------------------------------------------
# Texas-wide Valid Routing Region (Purple Coverage)
# ----------------------------------------------------
@app.route("/valid_region_texas")
def valid_region_texas():
    file = DATA_DIR / "valid_region_texas.geojson"
    with open(file) as f:
        return jsonify(json.load(f))


# ----------------------------------------------------
# Optional: Bridge edges highlight
# ----------------------------------------------------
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


# ----------------------------------------------------
# Main Routing Endpoint
# ----------------------------------------------------
@app.route("/route", methods=["POST"])
def route():
    data = request.get_json()

    start = tuple(data["start"])  # lon/lat
    end = tuple(data["end"])

    # Compute node path
    path = compute_route_lonlat(start, end)

    if len(path) < 2:
        return jsonify({"error": "No valid route found"}), 400

    # Convert node coords → lon/lat
    coords = []
    for node in path:
        x = G.nodes[node]["x"]
        y = G.nodes[node]["y"]
        lon, lat = to_ll.transform(x, y)
        coords.append([lon, lat])

    # Return GeoJSON LineString
    return jsonify({
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {
                "nodes": len(path)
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
    print("\n🚀 Flask server running...")
    app.run(debug=True)
