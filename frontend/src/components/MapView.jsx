import { useEffect, useMemo, useRef } from "react";
import L from "leaflet";
import { MapContainer, TileLayer, Marker, Popup, useMap, Polyline, Tooltip } from "react-leaflet";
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
  daysSchedule,
  dayKeys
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

  function makeIcon(colorName) {
  return new L.Icon({
    iconUrl: `https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-${colorName}.png`,
    shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png",
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41],
  });
}

const dayIconByKey = useMemo(() => {
  const out = {};
  const colorNames = ["red", "blue", "green", "orange", "violet", "grey"];
  if (!dayKeys) return out;

  dayKeys.forEach((day, idx) => {
    out[day] = makeIcon(colorNames[idx % colorNames.length]);
  });

  return out;
}, [dayKeys]);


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

const dayColors = ["#ef4444", "#3b82f6", "#22c55e", "#f59e0b", "#a855f7", "#14b8a6"];

const dayColorByKey = useMemo(() => {
  const out = {};
  if (!dayKeys) return out;

  dayKeys.forEach((day, idx) => {
    out[day] = dayColors[idx % dayColors.length];
  });

  return out;
}, [dayKeys]);

const poiMetaById = useMemo(() => {
  const out = {};
  if (!daysSchedule || !dayKeys) return out;

  dayKeys.forEach((day) => {
    (daysSchedule[day] || []).forEach((p, idx) => {
      out[p.id] = { day, order: idx + 1 };
    });
  });

  return out;
}, [daysSchedule, dayKeys]);



const poiDayById = useMemo(() => {


  const out = {};
  if (!daysSchedule || !dayKeys) return out;
  dayKeys.forEach((day) => {
    (daysSchedule[day] || []).forEach((p) => {
      out[p.id] = day;
    });
  });
  return out;
}, [daysSchedule, dayKeys]);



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

      {daysSchedule && dayKeys?.map((day, idx) => {
        const stops = daysSchedule[day] || [];
        const positions = stops
          .filter((p) => typeof p.lat === "number" && typeof p.lon === "number")
          .map((p) => [p.lat, p.lon]);

        if (positions.length < 2) return null;

        const color = dayColorByKey[day];

        return (
          <Polyline
            key={`poly-${day}`}
            positions={positions}
            pathOptions={{ color, weight: 4, opacity: 0.85 }}
          />
        );
      })}


      {pois.map((p) => {
        const isSelected = selectedIds.has(p.id);
        const day = daysSchedule ? poiDayById[p.id] : null;

        let icon;
        if (daysSchedule && day) {
          icon = dayIconByKey[day];          // ✅ icono por día (ruta)
        } else {
          const isSelected = selectedIds?.has?.(p.id);
          icon = isSelected ? redIcon : blueIcon; // fallback (modo candidatos)
        }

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
            <Tooltip direction="top" offset={[0, -8]} opacity={0.9}>
              {p.name || "POI"}
            </Tooltip>
            <Popup>
              <div style={{ fontSize: 13 }}>
                <strong>{p.name || "POI"}</strong>
                {poiMetaById[p.id] ? (
                  <div>
                    Día {poiMetaById[p.id].day} · Parada {poiMetaById[p.id].order}
                  </div>
                ) : null}
              </div>
            </Popup>
          </Marker>
        );
      })}
    </MapContainer>
  );
}
