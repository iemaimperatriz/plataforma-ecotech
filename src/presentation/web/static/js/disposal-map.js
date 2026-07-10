const locationBtn = document.getElementById("location-btn");
const feedback = document.getElementById("location-feedback");
const mapElement = document.getElementById("disposal-map");
const latField = document.getElementById("user-latitude");
const lngField = document.getElementById("user-longitude");
const pointSelect = document.getElementById("collection_point_id");
const fallbackLocationField = document.getElementById("fallback_location");
const collectionPointsData = Array.isArray(window.collectionPointsData)
  ? window.collectionPointsData
  : [];

if (mapElement) {
  const map = L.map(mapElement).setView([-5.52639, -47.49167], 12);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap",
  }).addTo(map);

  const ecotechIcon = L.icon({
    iconUrl: "/static/img/ecotech-icon.svg",
    iconSize: [48, 48],
    iconAnchor: [24, 48],
    popupAnchor: [0, -42],
    className: "ecotech-map-marker",
  });

  let userMarker = null;
  let userAccuracyCircle = null;
  const pointMarkersById = new Map();
  const pointsById = new Map();
  const bounds = [];
  let routeLine = null;
  let userLocation = null;

  const haversineDistanceKm = (lat1, lon1, lat2, lon2) => {
    const toRad = (deg) => (deg * Math.PI) / 180;
    const earthRadiusKm = 6371;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a =
      Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return earthRadiusKm * c;
  };

  const clearRoute = () => {
    if (routeLine) {
      map.removeLayer(routeLine);
      routeLine = null;
    }
  };

  const reverseGeocodeUserLocation = async (latitude, longitude) => {
    const endpoint = new URL("https://nominatim.openstreetmap.org/reverse");
    endpoint.searchParams.set("lat", String(latitude));
    endpoint.searchParams.set("lon", String(longitude));
    endpoint.searchParams.set("format", "jsonv2");
    endpoint.searchParams.set("accept-language", "pt-BR");

    const response = await fetch(endpoint.toString(), {
      headers: {
        "Accept-Language": "pt-BR,pt;q=0.9",
      },
    });

    if (!response.ok) {
      throw new Error("reverse_geocode_failed");
    }

    const data = await response.json();
    return data.display_name || "";
  };

  const renderUserLocation = async (position) => {
    const latitude = position.coords.latitude;
    const longitude = position.coords.longitude;
    const accuracy = position.coords.accuracy;

    latField.value = latitude.toFixed(6);
    lngField.value = longitude.toFixed(6);
    userLocation = { latitude, longitude };

    setUserMarker(latitude, longitude, undefined, accuracy);

    const precisionLabel = accuracy
      ? `Precisao aproximada de ${Math.round(accuracy)} m.`
      : "";

    feedback.textContent = accuracy
      ? `Localização encontrada. ${precisionLabel}`.trim()
      : "Localização encontrada.";

    try {
      const resolvedAddress = await reverseGeocodeUserLocation(latitude, longitude);
      if (resolvedAddress && fallbackLocationField) {
        fallbackLocationField.value = resolvedAddress;
      }

      const popupText = resolvedAddress
        ? `<strong>Sua localizacao</strong><br>${resolvedAddress}<br>Lat: ${latitude.toFixed(6)} | Lng: ${longitude.toFixed(6)}`
        : `<strong>Sua localizacao</strong><br>Lat: ${latitude.toFixed(6)} | Lng: ${longitude.toFixed(6)}`;
      setUserMarker(latitude, longitude, popupText, accuracy);
      userMarker.openPopup();

      feedback.textContent = resolvedAddress
        ? `Localizacao calibrada: ${resolvedAddress}. ${precisionLabel}`.trim()
        : feedback.textContent;
    } catch (error) {
      // Mantém a localização já exibida mesmo se o endereço não for resolvido.
    }

    await drawRouteToSelectedPoint();
  };

  const setUserMarker = (latitude, longitude, popupText, accuracyMeters) => {
    const markerPopup = popupText || "Sua localização";
    if (userMarker) {
      userMarker.setLatLng([latitude, longitude]);
      userMarker.setPopupContent(markerPopup);
    } else {
      userMarker = L.marker([latitude, longitude], { icon: ecotechIcon })
        .addTo(map)
        .bindPopup(markerPopup);
    }

    if (typeof accuracyMeters === "number" && !Number.isNaN(accuracyMeters)) {
      if (userAccuracyCircle) {
        userAccuracyCircle.setLatLng([latitude, longitude]);
        userAccuracyCircle.setRadius(accuracyMeters);
      } else {
        userAccuracyCircle = L.circle([latitude, longitude], {
          radius: accuracyMeters,
          color: "#2f6b3f",
          fillColor: "#6bb77b",
          fillOpacity: 0.18,
          weight: 1,
        }).addTo(map);
      }
    }

    map.setView([latitude, longitude], 13);
  };

  const focusCollectionPoint = (pointId) => {
    const marker = pointMarkersById.get(String(pointId));
    if (!marker) {
      return;
    }

    const position = marker.getLatLng();
    map.setView(position, 15);
    marker.openPopup();
    feedback.textContent = "Ponto selecionado destacado no mapa.";
  };

  const drawRouteToSelectedPoint = async () => {
    if (!userLocation || !pointSelect || !pointSelect.value || pointSelect.value === "0") {
      clearRoute();
      return;
    }

    const selectedPoint = pointsById.get(String(pointSelect.value));
    if (!selectedPoint) {
      clearRoute();
      return;
    }

    const startLat = userLocation.latitude;
    const startLng = userLocation.longitude;
    const endLat = Number(selectedPoint.latitude);
    const endLng = Number(selectedPoint.longitude);

    if (Number.isNaN(endLat) || Number.isNaN(endLng)) {
      clearRoute();
      return;
    }

    clearRoute();

    try {
      const routeUrl = `https://router.project-osrm.org/route/v1/driving/${startLng},${startLat};${endLng},${endLat}?overview=full&geometries=geojson`;
      const response = await fetch(routeUrl);
      if (!response.ok) {
        throw new Error("routing_request_failed");
      }

      const data = await response.json();
      if (!data.routes || data.routes.length === 0 || !data.routes[0].geometry) {
        throw new Error("routing_data_missing");
      }

      const route = data.routes[0];
      routeLine = L.geoJSON(route.geometry, {
        style: {
          color: "#2f6b3f",
          weight: 5,
          opacity: 0.88,
        },
      }).addTo(map);

      const routeDistanceKm = route.distance / 1000;
      const routeBounds = routeLine.getBounds();
      if (routeBounds.isValid()) {
        map.fitBounds(routeBounds, { padding: [35, 35] });
      }
      feedback.textContent = `Percurso calculado ate ${selectedPoint.name}: ${routeDistanceKm.toFixed(2)} km.`;
    } catch (error) {
      const straightLine = [
        [startLat, startLng],
        [endLat, endLng],
      ];
      routeLine = L.polyline(straightLine, {
        color: "#2f6b3f",
        weight: 4,
        opacity: 0.75,
        dashArray: "8,8",
      }).addTo(map);

      const straightDistanceKm = haversineDistanceKm(startLat, startLng, endLat, endLng);
      map.fitBounds(routeLine.getBounds(), { padding: [35, 35] });
      feedback.textContent = `Distancia em linha reta ate ${selectedPoint.name}: ${straightDistanceKm.toFixed(2)} km.`;
    }
  };

  collectionPointsData.forEach((point) => {
    const latitude = Number(point.latitude);
    const longitude = Number(point.longitude);
    if (Number.isNaN(latitude) || Number.isNaN(longitude)) {
      return;
    }

    pointsById.set(String(point.id), point);

    const marker = L.marker([latitude, longitude], { icon: ecotechIcon })
      .addTo(map)
      .bindPopup(`${point.name}<br>${point.address}`);
    pointMarkersById.set(String(point.id), marker);
    bounds.push([latitude, longitude]);
  });

  if (bounds.length > 0) {
    map.fitBounds(bounds, { padding: [35, 35] });
    feedback.textContent = `Foram carregados ${bounds.length} pontos de descarte no mapa.`;
  } else if (feedback) {
    feedback.textContent = "Nenhum ponto de descarte cadastrado para exibir no mapa.";
  }

  if (pointSelect) {
    if (!pointSelect.value || !pointMarkersById.has(String(pointSelect.value))) {
      pointSelect.value = "0";
    }
    pointSelect.addEventListener("change", (event) => {
      if (!event.target.value || event.target.value === "0") {
        clearRoute();
        feedback.textContent = `Foram carregados ${bounds.length} pontos de descarte no mapa.`;
        if (bounds.length > 0) {
          map.fitBounds(bounds, { padding: [35, 35] });
        }
        return;
      }

      focusCollectionPoint(event.target.value);
      drawRouteToSelectedPoint();
    });
  }

  if (locationBtn) {
    locationBtn.addEventListener("click", () => {
      if (!navigator.geolocation) {
        feedback.textContent = "Geolocalização não suportada pelo navegador.";
        return;
      }

      feedback.textContent = "Solicitando sua localização...";
      navigator.geolocation.getCurrentPosition(
        (position) => {
          renderUserLocation(position);
        },
        () => {
          feedback.textContent = "Não foi possível obter sua localização. Use o campo de localização manual.";
        },
        {
          enableHighAccuracy: true,
          timeout: 6000,
          maximumAge: 3000,
        }
      );

      // Se a leitura inicial vier com pouca precisão, o navegador pode refinar
      // automaticamente em leituras futuras sem impedir a exibição imediata.
    });
  }
}
