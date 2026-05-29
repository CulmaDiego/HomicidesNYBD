const API_BASE_URL = "http://localhost:8000";
const MAX_RADIUS_METERS = 5000;

const map = L.map("map", {
  zoomControl: true,
  preferCanvas: true,
}).setView([40.7128, -74.006], 11);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
}).addTo(map);

map.createPane("homicidesPane");
map.getPane("homicidesPane").style.zIndex = 410;
map.createPane("stationsPane");
map.getPane("stationsPane").style.zIndex = 420;
map.createPane("bufferPane");
map.getPane("bufferPane").style.zIndex = 430;
map.createPane("nearbyPane");
map.getPane("nearbyPane").style.zIndex = 440;
map.createPane("selectedPane");
map.getPane("selectedPane").style.zIndex = 450;

const stationsLayer = L.geoJSON(null, {
  pane: "stationsPane",
  pointToLayer: (_feature, latlng) =>
    L.circleMarker(latlng, {
      radius: 5,
      color: "#0f4c81",
      weight: 1.5,
      fillColor: "#1f78b4",
      fillOpacity: 0.85,
    }),
  onEachFeature: bindStationPopup,
}).addTo(map);

const homicidesLayer = L.geoJSON(null, {
  pane: "homicidesPane",
  pointToLayer: (_feature, latlng) =>
    L.circleMarker(latlng, {
      radius: 4,
      color: "#8f1f1a",
      weight: 0.8,
      fillColor: "#d83a34",
      fillOpacity: 0.55,
    }),
  onEachFeature: bindHomicidePopup,
}).addTo(map);

const bufferLayer = L.geoJSON(null, {
  pane: "bufferPane",
  style: {
    color: "#f08c2e",
    weight: 3,
    fillColor: "#f2a900",
    fillOpacity: 0.16,
  },
}).addTo(map);

const nearbyHomicidesLayer = L.geoJSON(null, {
  pane: "nearbyPane",
  pointToLayer: (_feature, latlng) =>
    L.circleMarker(latlng, {
      radius: 7,
      color: "#7d1712",
      weight: 2,
      fillColor: "#d83a34",
      fillOpacity: 0.95,
    }),
  onEachFeature: bindHomicidePopup,
}).addTo(map);

const selectedStationLayer = L.geoJSON(null, {
  pane: "selectedPane",
  pointToLayer: (_feature, latlng) =>
    L.circleMarker(latlng, {
      radius: 10,
      color: "#7b4a00",
      weight: 3,
      fillColor: "#f2a900",
      fillOpacity: 0.95,
    }),
  onEachFeature: bindStationPopup,
}).addTo(map);

const searchInput = document.querySelector("#station-search");
const suggestionsBox = document.querySelector("#suggestions");
const radiusInput = document.querySelector("#radius-input");
const consultButton = document.querySelector("#consult-button");
const clearButton = document.querySelector("#clear-button");
const loadingIndicator = document.querySelector("#loading");
const statusMessage = document.querySelector("#status-message");
const resultCard = document.querySelector("#result-card");
const resultStation = document.querySelector("#result-station");
const resultTotal = document.querySelector("#result-total");
const resultRadius = document.querySelector("#result-radius");
const resultBorough = document.querySelector("#result-borough");
const resultRoutes = document.querySelector("#result-routes");

let selectedStation = null;
let searchTimer = null;
let searchController = null;

initialize();

async function initialize() {
  setStatus("Cargando estaciones y homicidios...");

  try {
    const [stations, homicides] = await Promise.all([
      fetchJson(`${API_BASE_URL}/stations`),
      fetchJson(`${API_BASE_URL}/homicides`),
    ]);

    stationsLayer.addData(stations);
    homicidesLayer.addData(homicides);

    if (stationsLayer.getBounds().isValid()) {
      map.fitBounds(stationsLayer.getBounds(), { padding: [24, 24], maxZoom: 12 });
    }

    setStatus("Datos cargados. Selecciona una estacion para consultar.", "success");
  } catch (error) {
    setStatus(error.message, "error");
  }
}

searchInput.addEventListener("input", () => {
  const query = searchInput.value.trim();
  selectedStation = null;

  clearTimeout(searchTimer);

  if (searchController) {
    searchController.abort();
  }

  if (query.length < 2) {
    clearSuggestions();
    return;
  }

  searchTimer = setTimeout(() => searchStations(query), 280);
});

consultButton.addEventListener("click", consultNearbyHomicides);
clearButton.addEventListener("click", clearQuery);

document.addEventListener("click", (event) => {
  if (!suggestionsBox.contains(event.target) && event.target !== searchInput) {
    clearSuggestions();
  }
});

async function searchStations(query) {
  searchController = new AbortController();

  try {
    const stations = await fetchJson(
      `${API_BASE_URL}/stations/search?q=${encodeURIComponent(query)}&limit=10`,
      { signal: searchController.signal },
    );
    renderSuggestions(stations);
  } catch (error) {
    if (error.name !== "AbortError") {
      setStatus(error.message, "error");
    }
  }
}

function renderSuggestions(stations) {
  suggestionsBox.innerHTML = "";

  if (!stations.length) {
    const empty = document.createElement("div");
    empty.className = "suggestion-item";
    empty.textContent = "No se encontraron estaciones.";
    suggestionsBox.appendChild(empty);
    suggestionsBox.hidden = false;
    return;
  }

  stations.forEach((station) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "suggestion-item";
    button.setAttribute("role", "option");

    const name = document.createElement("span");
    name.className = "suggestion-name";
    name.textContent = station.station_name || `Estacion ${station.station_id}`;

    const meta = document.createElement("span");
    meta.className = "suggestion-meta";
    meta.textContent = [station.borough, formatRoutes(station.routes)]
      .filter(Boolean)
      .join(" | ");

    button.append(name, meta);
    button.addEventListener("click", () => selectStation(station));
    suggestionsBox.appendChild(button);
  });

  suggestionsBox.hidden = false;
}

function selectStation(station) {
  selectedStation = station;
  searchInput.value = station.station_name || `Estacion ${station.station_id}`;
  clearSuggestions();
  clearMapQueryLayers();
  resultCard.hidden = true;

  const lat = Number(station.latitude);
  const lng = Number(station.longitude);

  if (Number.isFinite(lat) && Number.isFinite(lng)) {
    const stationFeature = {
      type: "Feature",
      geometry: { type: "Point", coordinates: [lng, lat] },
      properties: station,
    };
    selectedStationLayer.addData(stationFeature);
    map.setView([lat, lng], 15);
  }

  setStatus("Estacion seleccionada. Ingresa un radio y consulta.", "success");
}

async function consultNearbyHomicides() {
  if (!selectedStation || selectedStation.station_id === undefined || selectedStation.station_id === null) {
    setStatus("Selecciona una estacion desde el buscador o desde el mapa.", "error");
    return;
  }

  const radius = Number(radiusInput.value);
  if (!Number.isInteger(radius) || radius <= 0 || radius > MAX_RADIUS_METERS) {
    setStatus(`El radio debe ser un entero entre 1 y ${MAX_RADIUS_METERS} metros.`, "error");
    return;
  }

  setLoading(true);
  setStatus("Consultando homicidios cercanos...");

  try {
    const payload = await fetchJson(
      `${API_BASE_URL}/stations/${encodeURIComponent(selectedStation.station_id)}/homicides/nearby?radius=${radius}`,
    );

    renderQueryResult(payload, radius);
    setStatus("Consulta completada.", "success");
  } catch (error) {
    setStatus(error.message, "error");
  } finally {
    setLoading(false);
  }
}

function renderQueryResult(payload, radius) {
  clearMapQueryLayers();

  const stationGeoJson = normalizeGeoJson(
    firstValue(payload, ["station", "estacion", "selected_station", "estacion_seleccionada"]),
  );
  const bufferGeoJson = normalizeGeoJson(
    firstValue(payload, ["buffer", "radio", "area", "area_busqueda", "zona_busqueda"]),
  );
  const homicidesGeoJson = normalizeGeoJson(
    firstValue(payload, ["homicides", "homicidios", "homicidios_cercanos", "nearby_homicides"]),
  );

  if (stationGeoJson) {
    selectedStationLayer.addData(stationGeoJson);
  } else {
    addSelectedStationFallback();
  }

  if (bufferGeoJson) {
    bufferLayer.addData(bufferGeoJson);
  } else {
    addRadiusFallback(radius);
  }

  if (homicidesGeoJson) {
    nearbyHomicidesLayer.addData(homicidesGeoJson);
  }

  updateResult(payload, homicidesGeoJson, radius);
  fitQueryBounds(radius);
}

function updateResult(payload, homicidesGeoJson, radius) {
  const stationPayload = firstValue(payload, ["station", "estacion", "selected_station", "estacion_seleccionada"]);
  const stationProperties = extractProperties(stationPayload);
  const totalFromPayload = firstValue(payload, ["total_homicidios", "total", "count", "conteo"]);
  const total = totalFromPayload ?? countFeatures(homicidesGeoJson);
  const station = { ...selectedStation, ...stationProperties };

  resultStation.textContent = station.station_name || station.name || station.nombre || "Estacion seleccionada";
  resultTotal.textContent = total;
  resultRadius.textContent = `${radius.toLocaleString("es-CO")} m`;
  resultBorough.textContent = station.borough || station.boro || station.district || station.distrito || "No disponible";
  resultRoutes.textContent = formatRoutes(station.routes || station.route || station.rutas) || "No disponible";
  resultCard.hidden = false;
}

function clearQuery() {
  selectedStation = null;
  searchInput.value = "";
  radiusInput.value = "500";
  clearSuggestions();
  clearMapQueryLayers();
  resultCard.hidden = true;
  setStatus("Consulta limpiada. Las capas generales permanecen visibles.", "success");
}

function clearMapQueryLayers() {
  selectedStationLayer.clearLayers();
  bufferLayer.clearLayers();
  nearbyHomicidesLayer.clearLayers();
}

function fitQueryBounds(radius) {
  const group = L.featureGroup([
    ...selectedStationLayer.getLayers(),
    ...bufferLayer.getLayers(),
    ...nearbyHomicidesLayer.getLayers(),
  ]);

  if (group.getLayers().length && group.getBounds().isValid()) {
    map.fitBounds(group.getBounds(), { padding: [34, 34], maxZoom: 16 });
    return;
  }

  const lat = Number(selectedStation?.latitude);
  const lng = Number(selectedStation?.longitude);
  if (Number.isFinite(lat) && Number.isFinite(lng)) {
    map.fitBounds(L.circle([lat, lng], { radius }).getBounds(), { padding: [34, 34] });
  }
}

function addSelectedStationFallback() {
  const lat = Number(selectedStation?.latitude);
  const lng = Number(selectedStation?.longitude);
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    return;
  }

  selectedStationLayer.addData({
    type: "Feature",
    geometry: { type: "Point", coordinates: [lng, lat] },
    properties: selectedStation,
  });
}

function addRadiusFallback(radius) {
  const lat = Number(selectedStation?.latitude);
  const lng = Number(selectedStation?.longitude);
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    return;
  }

  L.circle([lat, lng], {
    radius,
    pane: "bufferPane",
    color: "#f08c2e",
    weight: 3,
    fillColor: "#f2a900",
    fillOpacity: 0.16,
  }).addTo(bufferLayer);
}

function bindStationPopup(feature, layer) {
  const properties = feature.properties || {};
  const name = firstValue(properties, ["station_name", "name", "nombre", "estacion"]) || "Estacion";
  const borough = firstValue(properties, ["borough", "boro", "district", "distrito"]) || "No disponible";
  const routes = formatRoutes(firstValue(properties, ["routes", "route", "rutas"])) || "No disponible";

  layer.bindPopup(`
    <span class="popup-title">${escapeHtml(name)}</span>
    <span class="popup-meta">Distrito: ${escapeHtml(borough)}</span><br>
    <span class="popup-meta">Rutas: ${escapeHtml(routes)}</span>
  `);

  layer.on("click", (event) => {
    const latlng = event.latlng;
    const station = {
      station_id: firstValue(properties, ["station_id", "id", "gid"]),
      station_name: name,
      borough,
      routes,
      latitude: latlng.lat,
      longitude: latlng.lng,
    };
    selectStation(station);
  });
}

function bindHomicidePopup(feature, layer) {
  const properties = feature.properties || {};
  const homicideId =
    firstValue(properties, ["id", "homicide_id", "homicidio_id", "objectid", "OBJECTID"]) || "No disponible";

  layer.bindPopup(`
    <span class="popup-title">Homicidio</span>
    <span class="popup-meta">ID: ${escapeHtml(homicideId)}</span>
  `);
}

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  let payload = null;

  try {
    payload = await response.json();
  } catch (_error) {
    payload = null;
  }

  if (!response.ok) {
    const detail = payload?.detail || `Error HTTP ${response.status}`;
    throw new Error(detail);
  }

  return payload;
}

function normalizeGeoJson(value) {
  if (!value) {
    return null;
  }

  if (typeof value === "string") {
    try {
      value = JSON.parse(value);
    } catch (_error) {
      return null;
    }
  }

  if (value.type === "FeatureCollection" || value.type === "Feature") {
    return value;
  }

  if (value.type && value.coordinates) {
    return { type: "Feature", geometry: value, properties: {} };
  }

  if (Array.isArray(value)) {
    return { type: "FeatureCollection", features: value };
  }

  return null;
}

function extractProperties(value) {
  if (!value) {
    return {};
  }

  if (value.properties) {
    return value.properties;
  }

  if (value.type === "FeatureCollection" && value.features?.[0]?.properties) {
    return value.features[0].properties;
  }

  return typeof value === "object" ? value : {};
}

function countFeatures(geojson) {
  if (!geojson) {
    return 0;
  }

  if (geojson.type === "FeatureCollection") {
    return geojson.features?.length || 0;
  }

  return geojson.type === "Feature" ? 1 : 0;
}

function firstValue(source, keys) {
  if (!source) {
    return null;
  }

  for (const key of keys) {
    if (source[key] !== undefined && source[key] !== null && source[key] !== "") {
      return source[key];
    }
  }

  return null;
}

function formatRoutes(routes) {
  if (!routes) {
    return "";
  }

  if (Array.isArray(routes)) {
    return routes.join(", ");
  }

  if (typeof routes === "object") {
    return Object.values(routes).flat().join(", ");
  }

  return String(routes);
}

function clearSuggestions() {
  suggestionsBox.innerHTML = "";
  suggestionsBox.hidden = true;
}

function setLoading(isLoading) {
  loadingIndicator.hidden = !isLoading;
  consultButton.disabled = isLoading;
}

function setStatus(message, type = "") {
  statusMessage.textContent = message;
  statusMessage.className = `status-message ${type}`.trim();
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
