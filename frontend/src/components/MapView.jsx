import { useEffect, useMemo, useRef } from "react";
import L from "leaflet";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import "../map/fixLeafletIcons";

function MapController({ focusPoi }) {
  const map = useMap();

  useEffect(() => {
    if (!focusPoi) return;
    map.setView([focusPoi.lat, focusPoi.lon], Math.max(map.getZoom(), 14), {
      animate: true,
    });
  }, [focusPoi, map]);

  return null;
}

export default function MapView({
  center,
  pois,
  selectedIds,
  focusPoi,
  focusPoiId,
  onMarkerClick,
}) {
  const markerRefs = useRef({}); // { [poiId]: leafletMarker }

  const redIcon = useMemo(
    () =>
      new L.Icon({
        iconUrl:
          "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png",
        shadowUrl:
          "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41],
      }),
    []
  );

  const blueIcon = useMemo(
    () =>
      new L.Icon({
        iconUrl:
          "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-blue.png",
        shadowUrl:
          "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41],
      }),
    []
  );

  // 👇 cuando cambie focusPoiId, abrimos el popup
  useEffect(() => {
    if (!focusPoiId) return;
    const m = markerRefs.current[focusPoiId];
    if (m) {
      // a veces conviene un micro delay para asegurar render
      setTimeout(() => {
        try {
          m.openPopup();
        } catch {}
      }, 0);
    }
  }, [focusPoiId]);

  const [lat, lon] = center;

  return (
    <MapContainer
      center={[lat, lon]}
      zoom={13}
      style={{ height: "100%", width: "100%" }}
      scrollWheelZoom={true}
    >
      <TileLayer
        attribution='&copy; OpenStreetMap contributors &copy; CARTO'
        url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
      />

      <MapController focusPoi={focusPoi} />

      {pois.map((p) => {
        const isSelected = selectedIds.has(p.id);
        const icon = isSelected ? redIcon : blueIcon;

        return (
          <Marker
            key={p.id}
            position={[p.lat, p.lon]}
            icon={icon}
            ref={(ref) => {
              if (ref) markerRefs.current[p.id] = ref;
            }}
            eventHandlers={{
              click: () => onMarkerClick?.(p.id),
            }}
          >
            <Popup>
              <div style={{ fontSize: 13 }}>
                <strong>{p.name || "POI"}</strong>
                <div>{isSelected ? "✅ Seleccionado" : "Candidato"}</div>
              </div>
            </Popup>
          </Marker>
        );
      })}
    </MapContainer>
  );
}
