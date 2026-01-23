from flask import Flask, render_template, jsonify, request
import json
from pathlib import Path
from pyproj import Transformer

from route_solver import compute_route_lonlat
from snap_to_graph import G  # your loaded navigation graph

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

DATA_DIR = Path("../data")

# -----------------------
# Static layers (for map display)
# -----------------------
with open(DATA_DIR / "navigable_water.geojson") as f:
    NAV_WATER = json.load(f)

with open(DATA_DIR / "corridors.geojson") as f:
    CORRIDORS = json.load(f)

# -----------------------
# Projections
# MUST match what you used when building the graph
# -----------------------
UTM_EPSG = "EPSG:32616"
to_utm = Transformer.from_crs("EPSG:4326", UTM_EPSG, always_xy=True)
to_ll  = Transformer.from_crs(UTM_EPSG, "EPSG:4326", always_xy=True)


# -----------------------
# Routes
# -----------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/navigable_water")
def navigable_water():
    return jsonify(NAV_WATER)

@app.route("/corridors")
def corridors():
    return jsonify(CORRIDORS)

@app.route("/route", methods=["POST"])
def compute_route():
    try:
        data = request.get_json()
        start_ll = tuple(data["start"])
        end_ll = tuple(data["end"])

        # Compute path in graph node IDs
        path = compute_route_lonlat(start_ll, end_ll)

        if len(path) < 2:
            return jsonify({"error": "No valid route found"}), 400

        # Convert graph nodes → lon/lat
        coords = []
        for node in path:
            x = G.nodes[node]["x"]
            y = G.nodes[node]["y"]
            lon, lat = to_ll.transform(x, y)
            coords.append([lon, lat])

        return jsonify({
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"role": "route"},
                    "geometry": {
                        "type": "LineString",
                        "coordinates": coords
                    }
                },
                {
                    "type": "Feature",
                    "properties": {"role": "snap_start"},
                    "geometry": {
                        "type": "Point",
                        "coordinates": coords[0]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {"role": "snap_end"},
                    "geometry": {
                        "type": "Point",
                        "coordinates": coords[-1]
                    }
                }
            ]
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400


if __name__ == "__main__":
    app.run(debug=True)



