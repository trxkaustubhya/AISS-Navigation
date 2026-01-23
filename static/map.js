// ================================
// Map initialization
// ================================
const map = L.map("map").setView([0, 0], 2);
let corridorLayer = null;

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 18,
}).addTo(map);

// ================================
// Global state
// ================================
let waterLayer = null;
let routeLayer = null;
let startMarker = null;
let endMarker = null;

let startPoint = null;
let endPoint = null;
let clickState = 0; // 0 = waiting for start, 1 = waiting for end

// ================================
// Reset function (SINGLE SOURCE OF TRUTH)
// ================================
function resetRoutingState() {
  if (routeLayer) {
    map.removeLayer(routeLayer);
    routeLayer = null;
  }
  if (startMarker) {
    map.removeLayer(startMarker);
    startMarker = null;
  }
  if (endMarker) {
    map.removeLayer(endMarker);
    endMarker = null;
  }

  startPoint = null;
  endPoint = null;
  clickState = 0;
}

// ================================
// Load navigable water
// ================================
fetch("/navigable_water")
  .then((res) => res.json())
  .then((data) => {
    waterLayer = L.geoJSON(data, {
      style: {
        color: "#2b8cbe",
        weight: 1,
        fillOpacity: 0.4,
      },
    }).addTo(map);

    map.fitBounds(waterLayer.getBounds(), { padding: [20, 20] });
  });

// ================================
// Load marine corridors
// ================================
fetch("/corridors")
  .then((res) => res.json())
  .then((data) => {
    corridorLayer = L.geoJSON(data, {
      style: {
        color: "#08306b",
        weight: 2,
        dashArray: "6,4",
        fillOpacity: 0.15,
      },
    }).addTo(map);
  });

// ================================
// Map click handler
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

// ================================
// Compute route (ROBUST VERSION)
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
          throw new Error(err.error || err.message || "Routing failed");
        });
      }
      return res.json();
    })
    .then((geojson) => {
      // Safety: ensure valid LineString
      if (
        !geojson.features ||
        geojson.features.length === 0 ||
        geojson.features[0].geometry.coordinates.length < 2
      ) {
        throw new Error("Invalid route geometry returned");
      }

      if (routeLayer) {
        map.removeLayer(routeLayer);
        routeLayer = null;
      }

      routeLayer = L.geoJSON(geojson, {
        style: {
          color: "red",
          weight: 3,
          opacity: 0,
        },
      });

      const bounds = routeLayer.getBounds();
      if (!bounds.isValid()) {
        throw new Error("Route bounds invalid");
      }

      map.flyToBounds(bounds, {
        padding: [40, 40],
        duration: 1.5,
      });

      map.once("moveend", () => {
        routeLayer.addTo(map);

        // Fade-in animation
        let opacity = 0;
        const fade = setInterval(() => {
          opacity += 0.1;
          routeLayer.setStyle({ opacity });
          if (opacity >= 1) {
            clearInterval(fade);
            routeLayer.setStyle({ opacity: 1 });
          }
        }, 40);
      });
    })
    .catch((err) => {
      alert(err.message);
      resetRoutingState();
    });
}

// ================================
// Clear Route button
// ================================
document.getElementById("clearRouteBtn").addEventListener("click", () => {
  resetRoutingState();
});
