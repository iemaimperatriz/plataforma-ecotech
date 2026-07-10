const latInput = document.getElementById("point-latitude");
const lngInput = document.getElementById("point-longitude");
const mapContainer = document.getElementById("admin-point-map");
const addressInput = document.getElementById("point-address") || document.getElementById("address");
const searchAddressButton = document.getElementById("search-address-on-map");
const geocodeFeedback = document.getElementById("address-geocode-feedback");

if (mapContainer && latInput && lngInput) {
  const map = L.map(mapContainer).setView([-5.52639, -47.49167], 12);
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

  let marker = null;

  const updateMarker = (lat, lng) => {
    if (marker) {
      marker.setLatLng([lat, lng]);
    } else {
      marker = L.marker([lat, lng], { icon: ecotechIcon }).addTo(map);
    }
  };

  const setFeedback = (message, level = "info") => {
    if (!geocodeFeedback) {
      return;
    }

    geocodeFeedback.textContent = message;
    geocodeFeedback.dataset.level = level;
  };

  map.on("click", (event) => {
    const { lat, lng } = event.latlng;
    latInput.value = lat.toFixed(6);
    lngInput.value = lng.toFixed(6);
    updateMarker(lat, lng);
    setFeedback("Coordenadas atualizadas pelo mapa.", "success");
  });

  const searchAddressOnMap = async () => {
    if (!addressInput) {
      setFeedback("Campo de endereço não encontrado.", "error");
      return;
    }

    const query = (addressInput.value || "").trim();
    if (!query) {
      setFeedback("Informe o endereço ou CEP antes de buscar.", "warning");
      addressInput.focus();
      return;
    }

    if (searchAddressButton) {
      searchAddressButton.disabled = true;
    }
    setFeedback("Buscando localização...", "info");

    try {
      const endpoint = new URL("https://nominatim.openstreetmap.org/search");
      endpoint.searchParams.set("q", query);
      endpoint.searchParams.set("format", "jsonv2");
      endpoint.searchParams.set("limit", "1");
      endpoint.searchParams.set("countrycodes", "br");

      const response = await fetch(endpoint.toString(), {
        headers: {
          "Accept-Language": "pt-BR,pt;q=0.9",
        },
      });

      if (!response.ok) {
        throw new Error("Falha ao consultar o serviço de mapas.");
      }

      const results = await response.json();
      if (!Array.isArray(results) || results.length === 0) {
        setFeedback("Endereço/CEP não encontrado. Tente informar cidade e estado.", "warning");
        return;
      }

      const firstResult = results[0];
      const lat = parseFloat(firstResult.lat);
      const lng = parseFloat(firstResult.lon);

      if (Number.isNaN(lat) || Number.isNaN(lng)) {
        throw new Error("Coordenadas inválidas retornadas pelo serviço.");
      }

      latInput.value = lat.toFixed(6);
      lngInput.value = lng.toFixed(6);
      updateMarker(lat, lng);
      map.setView([lat, lng], 15);
      setFeedback("Localização encontrada e coordenadas preenchidas.", "success");
    } catch (error) {
      setFeedback("Não foi possível buscar no mapa agora. Tente novamente.", "error");
    } finally {
      if (searchAddressButton) {
        searchAddressButton.disabled = false;
      }
    }
  };

  if (searchAddressButton) {
    searchAddressButton.addEventListener("click", () => {
      searchAddressOnMap();
    });
  }

  if (addressInput) {
    addressInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && searchAddressButton) {
        event.preventDefault();
        searchAddressOnMap();
      }
    });
  }

  const initialLat = parseFloat(latInput.value);
  const initialLng = parseFloat(lngInput.value);
  if (!Number.isNaN(initialLat) && !Number.isNaN(initialLng)) {
    updateMarker(initialLat, initialLng);
    map.setView([initialLat, initialLng], 13);
  }
}
