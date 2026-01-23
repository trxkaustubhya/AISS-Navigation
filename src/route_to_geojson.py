import json

with open("../data/route_latlon.json") as f:
    coords = json.load(f)

geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {
            "type": "route"
        },
        "geometry": {
            "type": "LineString",
            "coordinates": coords
        }
    }]
}

with open("../data/route.geojson", "w") as f:
    json.dump(geojson, f)

print("Written: data/route.geojson")
