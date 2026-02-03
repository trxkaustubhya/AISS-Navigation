// ================================
// Map initialization
// ================================
const map = L.map("map").setView([27, -90], 5);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 18,
}).addTo(map);

// ================================
// Global state
// ================================
let routeLayer = null;
let startMarker = null;
let endMarker = null;

let startPoint = null;
let endPoint = null;
let clickState = 0; // 0=start, 1=end

// ================================
// Reset routing
// ================================
function resetRoutingState() {
  if (routeLayer) map.removeLayer(routeLayer);
  if (startMarker) map.removeLayer(startMarker);
  if (endMarker) map.removeLayer(endMarker);

  routeLayer = null;
  startMarker = null;
  endMarker = null;

  startPoint = null;
  endPoint = null;
  clickState = 0;
}

// ================================
// Load Navigable Water
// ================================
fetch("/navigable_water")
  .then((res) => res.json())
  .then((data) => {
    L.geoJSON(data, {
      style: {
        color: "#0066cc",
        weight: 1,
        fillOpacity: 0.15,
      },
    }).addTo(map);

    console.log("✅ Navigable water loaded");
  });

// ================================
// Load Texas Routing Coverage (Purple Region)
// ================================
fetch("/valid_region_texas")
  .then((res) => res.json())
  .then((data) => {
    L.geoJSON(data, {
      style: {
        color: "purple",
        weight: 2,
        fillColor: "violet",
        fillOpacity: 0.25,
      },
    }).addTo(map);

    console.log("✅ Texas-wide valid routing region loaded");
  });

// ================================
// Load NEW Routing Coverage (V2)
// ================================
fetch("/valid_region_texas_v2")
  .then((res) => res.json())
  .then((data) => {
    L.geoJSON(data, {
      style: {
        color: "red",
        weight: 2,
        fillColor: "red",
        fillOpacity: 0.15,
      },
    }).addTo(map);

    console.log("✅ NEW routing region (v2) loaded");
  });



// ================================
// Load Bridge Edges (Blue Highlight)
// ================================
fetch("/bridge_edges")
  .then((res) => res.json())
  .then((data) => {
    L.geoJSON(data, {
      style: {
        color: "blue",
        weight: 3,
        opacity: 1.0,
      },
    }).addTo(map);

    console.log("✅ Bridge edges highlighted");
  });

// ================================
// Load Corridors (Optional)
// ================================
fetch("/corridors")
  .then((res) => res.json())
  .then((data) => {
    L.geoJSON(data, {
      style: {
        color: "#08306b",
        weight: 2,
        dashArray: "6,4",
        fillOpacity: 0.0,
      },
    }).addTo(map);

    console.log("✅ Corridors loaded");
  });

// ================================
// Click Handler
// ================================
map.on("click", (e) => {
  const { lat, lng } = e.latlng;

  if (clickState === 0) {
    resetRoutingState();

    startMarker = L.marker([lat, lng])
      .addTo(map)
      .bindPopup("Start")
      .openPopup();

    startPoint = [lng, lat];
    clickState = 1;
  } else {
    endMarker = L.marker([lat, lng])
      .addTo(map)
      .bindPopup("End")
      .openPopup();

    endPoint = [lng, lat];
    clickState = 0;

    computeRoute();
  }
});

fetch("/graph_nodes_v2")
  .then((res) => res.json())
  .then((data) => {
    L.geoJSON(data, {
      pointToLayer: (f, latlng) =>
        L.circleMarker(latlng, {
          radius: 2,
          color: "red",
          fillOpacity: 0.6,
        }),
    }).addTo(map);

    console.log("✅ Graph nodes V2 loaded");
  });


// ================================
// Compute Route
// ================================
function computeRoute() {
  fetch("/route", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      start: startPoint,
      end: endPoint,
    }),
  })
    .then((res) => {
      if (!res.ok) {
        return res.json().then((err) => {
          throw new Error(err.error || "Routing failed");
        });
      }
      return res.json();
    })
    .then((geojson) => {
      if (routeLayer) map.removeLayer(routeLayer);

      // Route line = bright green
      routeLayer = L.geoJSON(geojson, {
        style: {
          color: "lime",
          weight: 5,
          opacity: 1.0,
        },
      }).addTo(map);

      map.flyToBounds(routeLayer.getBounds(), {
        padding: [40, 40],
        duration: 1.2,
      });

      console.log("✅ Route drawn");
    })
    .catch((err) => {
      alert(err.message);
      resetRoutingState();
    });
}

// ================================
// Clear Route Button
// ================================
document.getElementById("clearRouteBtn").addEventListener("click", () => {
  resetRoutingState();
});
