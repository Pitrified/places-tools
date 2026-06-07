/* Render a Leaflet map from a #map-data JSON payload. */
(function () {
  const dataEl = document.getElementById("map-data");
  const mapEl = document.getElementById("map");
  if (!dataEl || !mapEl || typeof L === "undefined") return;

  let payload;
  try {
    payload = JSON.parse(dataEl.textContent || "{}");
  } catch (e) {
    console.error("map-data not valid JSON", e);
    return;
  }

  const map = L.map("map");
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(map);

  const places = (payload.places || []).filter(p => p.lat !== null && p.lng !== null);
  if (!places.length) {
    map.setView([0, 0], 2);
    return;
  }

  const bounds = [];
  for (const p of places) {
    const marker = L.marker([p.lat, p.lng]).addTo(map);
    const parts = [`<strong>${escapeHtml(p.name)}</strong>`];
    if (p.note) parts.push(escapeHtml(p.note));
    if (p.place_id) parts.push(`<a href="/places/${encodeURIComponent(p.place_id)}">Open detail</a>`);
    marker.bindPopup(parts.join("<br>"));
    bounds.push([p.lat, p.lng]);
  }

  if (bounds.length === 1) {
    map.setView(bounds[0], 14);
  } else {
    map.fitBounds(bounds, { padding: [24, 24] });
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, c => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }
})();
