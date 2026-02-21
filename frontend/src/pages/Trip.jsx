import { useEffect, useMemo, useState, useRef } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import AppShell from "../components/AppShell";
import { apiFetch } from "../api/client";
import MapView from "../components/MapView";


function getPoiScore(poi) {
  // intenta varios nombres típicos
  const v =
    poi.final_score ??
    poi.score ??
    poi.total_score ??
    poi.rank_score ??
    null;
  return typeof v === "number" ? v : null;
}

function getPoiInterest(poi) {
  // campo que indique el interés por el cual fue seleccionado
  return (
    poi.matched_interest ??
    poi.interest ??
    poi.reason_interest ??
    poi.best_interest ??
    poi.category_interest ??
    null
  );
}

function RouteView({ schedule, onFocusPoi, registerRow }) {
  const byDay = schedule?.by_day || {};
  const dayKeys = Object.keys(byDay).sort((a, b) => Number(a) - Number(b));

  return (
    <div style={routeStyles.full}>
      {dayKeys.map((day) => {
        const stops = byDay[day] || [];
        return (
          <div key={day} style={routeStyles.dayCard}>
            <div style={routeStyles.dayHeader}>
              <div style={routeStyles.dayTitle}>Día {day}</div>
              <div style={routeStyles.dayMeta}>{stops.length} paradas</div>
            </div>

            <ul style={routeStyles.stopList}>
              {stops.map((p, idx) => (
                <li
                  key={p.id}
                  style={routeStyles.stopItem}
                  ref={(el) => registerRow?.(p.id, el)}
                  onClick={() => onFocusPoi?.(p, day, idx + 1)}
                  title="Centrar y resaltar en el mapa"
                >
                  <span style={routeStyles.badge}>{idx + 1}</span>
                  <span style={routeStyles.stopName}>{p.name || "(sin nombre)"}</span>
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </div>
  );
}

const routeStyles = {
  full: {
    maxHeight: "55vh",
    overflow: "auto",
    display: "grid",
    gap: 10
  },
  dayCard: {
    border: "1px solid var(--border)",
    borderRadius: 12,
    background: "rgba(0,0,0,0.18)",
    padding: 12,
    whiteSpace: "pre-wrap",
  },
  dayHeader: {
    display: "flex",
    alignItems: "baseline",
    justifyContent: "space-between",
    marginBottom: 10,
  },
  dayTitle: { fontSize: 13, fontWeight: 800, color: "var(--text)" },
  dayMeta: { fontSize: 12, color: "var(--muted)" },

  stopList: {
    listStyle: "none",
    padding: 0,
    margin: 0,
    display: "grid",
    gap: 8,
  },
  stopItem: {
    display: "flex",
    alignItems: "center",
    gap: 10,
    cursor: "pointer",
    padding: "8px 10px",
    borderRadius: 10,
    border: "1px solid var(--border)",
    background: "rgba(255,255,255,0.02)",
  },
  badge: {
    width: 22,
    height: 22,
    borderRadius: 7,
    border: "1px solid var(--border)",
    display: "grid",
    placeItems: "center",
    fontSize: 12,
    color: "var(--muted)",
    flex: "0 0 auto",
  },
  stopName: { color: "var(--text)", fontSize: 13, fontWeight: 700 },
};




export default function Trip() {
  const { tripId } = useParams();
  const navigate = useNavigate();
  const [state, setState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [activePoiId, setActivePoiId] = useState(null);
  const [focusPoi, setFocusPoi] = useState(null);
  const [focusPoiId, setFocusPoiId] = useState(null);
  const poiRefs = useRef({});



  // selección local de ids (checkboxes)
  const [selectedIds, setSelectedIds] = useState(new Set());
  const selectedCount = selectedIds.size;

  async function loadState() {
    const data = await apiFetch(`/trip/${tripId}/state`);
    setState(data);

    // si ya hay seleccionados en backend, inicializa checkboxes
    const initial = new Set((data.pois_selected || []).map((p) => p.id));
    setSelectedIds(initial);
    return data;
  }

  async function ensurePois(data) {
    const days = Number(data?.trip?.days || 1);
    const limit = Math.max(10, days * 15);

    const hasCandidates = (data?.pois_candidates || []).length > 0;
    if (hasCandidates) return;

    // autogenerar POIs
    await apiFetch(`/trip/${tripId}/pois?radius_m=7000&limit=${limit}`);
  }

  useEffect(() => {
    let mounted = true;

    (async () => {
      try {
        setError("");
        setLoading(true);

        const data = await loadState();
        await ensurePois(data);

        if (mounted) {
          await loadState(); // refresca tras generación
        }
      } catch (e) {
        if (mounted) setError(e.message || "Error cargando el viaje");
      } finally {
        if (mounted) setLoading(false);
      }
    })();

    return () => {
      mounted = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tripId]);

  const trip = state?.trip;
  const hasRoute = Boolean(state?.schedule);
  const candidates = state?.pois_candidates || [];
  const visibleCandidates = candidates;
  const poisForMap = hasRoute ? (state?.pois_selected || []) : visibleCandidates;

  // límite visual (por si backend devuelve más)
  const maxCandidates = useMemo(() => {
    const days = Number(trip?.days || 1);
    return Math.max(10, days * 15);
  }, [trip?.days]);

  

  function toggleSelected(poiId) {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(poiId)) next.delete(poiId);
      else next.add(poiId);
      return next;
    });
  }

  async function saveSelection() {
    try {
      setBusy(true);
      setError("");
      await apiFetch(`/trip/${tripId}/pois`, {
        method: "PUT",
        body: JSON.stringify({
          selected_ids: Array.from(selectedIds),
        }),
      });
      await loadState();
    } catch (e) {
      setError(e.message || "Error guardando la selección");
    } finally {
      setBusy(false);
    }
  }

  async function rerollPoi(poiId) {
    // Regla: reroll solo si NO está seleccionado
    if (selectedIds.has(poiId)) return;

    try {
      setBusy(true);
      setError("");

      await apiFetch(`/trip/${tripId}/pois/reroll`, {
        method: "POST",
        body: JSON.stringify({
          discard_id: poiId,
          radius_m: 7000,
          apply: true, // reemplaza el POI en candidatos en backend
        }),
      });

      await loadState();
    } catch (e) {
      setError(e.message || "Error haciendo reroll");
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <AppShell title="Travel Planner" subtitle="Cargando viaje...">
        <p style={{ color: "var(--muted)" }}>Cargando puntos de interés...</p>
      </AppShell>
    );
  }

  if (error && !state) {
    return (
      <AppShell title="Travel Planner" subtitle="Error">
        <p style={{ color: "rgba(255,200,200,0.95)" }}>{error}</p>
        <Link to="/" style={{ color: "var(--text)" }}>
          Volver
        </Link>
      </AppShell>
    );
  }

  function handleMarkerClick(poiId) {
  setActivePoiId(poiId);
  const el = poiRefs.current[poiId];
  if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
}


async function generateOptimizedRoute() {
  try {
    setBusy(true);
    setError("");

    // 1) Guardar selección
    await apiFetch(`/trip/${tripId}/pois`, {
      method: "PUT",
      body: JSON.stringify({ selected_ids: Array.from(selectedIds) }),
    });

    // 2) Clustering por días
    await apiFetch(`/trip/${tripId}/schedule/cluster`, { method: "POST" });

    // 3) Optimización (orden días + orden intra-día) + elección de algoritmo
    const algorithm = "nn_2opt"; // por ejemplo: "nn" | "nn_2opt" | "held_karp" | "hybrid"
    const heldKarpThreshold = 10;
    const robustnessRuns = 10;
    const logMetrics = true;

    const params = new URLSearchParams({
      algorithm,
      held_karp_threshold: String(heldKarpThreshold),
      robustness_runs: String(robustnessRuns),
      log_metrics: String(logMetrics),
    });

    await apiFetch(`/trip/${tripId}/schedule/optimize?${params.toString()}`, {
      method: "POST",
    });

    // 4) Refrescar state
    await loadState();
  } catch (e) {
    setError(e.message || "Error generando la ruta optimizada");
  } finally {
    setBusy(false);
  }
}

const daysSchedule = state?.schedule?.by_day || {};
const dayKeys = Object.keys(daysSchedule).sort((a, b) => Number(a) - Number(b));

function selectAllPOIs() {
  if (!visibleCandidates || visibleCandidates.length === 0) return;

  const allIds = visibleCandidates.map(p => p.id);
  setSelectedIds(new Set(allIds));
}

  return (
    <AppShell
      title="Travel Planner"
      subtitle={
        trip
          ? `${trip.destination} · ${trip.days} días · ${(trip.interests || []).join(", ")}`
          : ""
      }
    >
      <div style={styles.layout}>
        {/* Columna lista */}
        <section style={styles.left}>
          <div style={styles.headerRow}>
            <div>
              <div style={{ display: "flex", alignItems: "center", width: "100%" }}>
                <div style={{...styles.h2, flex:1, minWidth:0}}>
                  {hasRoute ? "Puntos de interés finales" : "Puntos de interés"}
                  
                </div>

                {!hasRoute && (
                  <button
                    onClick={selectAllPOIs}
                    style={{
                      marginLeft: "auto",
                      fontSize: "12px",
                      flexShrink: 0,
                      padding: "4px 8px",
                      whiteSpace: "nowrap",
                      cursor: "pointer",
                      backgroundColor: "#292828",
                      borderBlockColor: "#7a7979",
                    }}
                  >
                    Seleccionar todos
                  </button>
                )}
              </div>
              <div style={styles.small}>
                {hasRoute ? "Ruta generada y optimizada" : `Mostrando ${visibleCandidates.length} candidatos`}
              </div>
            </div>

          </div>

          {error ? <div style={styles.error}>{error}</div> : null}

          {hasRoute ? (
  <RouteView 
    schedule={state.schedule}
    registerRow={(id, el) => {
      if (el) poiRefs.current[id] = el;   // ✅ necesario para scroll desde marker
    }}
    onFocusPoi={(p) => {
      setActivePoiId(p.id);
      setFocusPoi({ lat: p.lat, lon: p.lon });  // ✅ centra el mapa
      setFocusPoiId(p.id);                      // ✅ abre popup
    }}
  />
) : (
  visibleCandidates.length === 0 ? (
    <div style={styles.empty}>
      No se han encontrado POIs. Prueba con otro destino o ajusta intereses.
    </div>
  ) : (
    <ul style={styles.list}>
      {visibleCandidates.map((poi) => {
        const checked = selectedIds.has(poi.id);
        const score = getPoiScore(poi);
        const interest = getPoiInterest(poi);

        return (
          <li
            key={poi.id}
            style={{
              ...styles.item,
              ...(activePoiId === poi.id && !checked ? styles.itemActive : {}),
              ...(checked ? styles.itemSelected : {}),
            }}
            onClick={() => {
              setActivePoiId(poi.id);
              setFocusPoiId(poi.id);
              setFocusPoi({ lat: poi.lat, lon: poi.lon });
            }}
            ref={(el) => {
              if (el) poiRefs.current[poi.id] = el;
            }}
          >
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                toggleSelected(poi.id);
              }}
              style={{
                ...styles.checkbox,
                ...(checked ? styles.checkboxOn : {}),
              }}
              aria-label={checked ? "Seleccionado" : "No seleccionado"}
            >
              {checked && <span style={styles.checkmark}>✓</span>}
            </button>

            <div style={styles.itemBody}>
              <div style={styles.itemTop}>
                <div style={styles.name}>{poi.name || "(sin nombre)"}</div>

                <div style={styles.meta}>
                  <span style={styles.pill}>
                    Score:{" "}
                    <strong>{score !== null ? score.toFixed(3) : "—"}</strong>
                  </span>

                  <span style={styles.pill}>
                    Interés: <strong>{interest ? String(interest) : "—"}</strong>
                  </span>
                </div>
              </div>
            </div>
          </li>
        );
      })}
    </ul>
  )
)}

        </section>

        <section style={styles.right}>
          <div style={styles.h2}>Mapa</div>

          <div style={styles.mapBox}>
            {trip?.lat && trip?.lon ? (
              <MapView
                center={[trip.lat, trip.lon]}
                pois={hasRoute ? dayKeys.flatMap((k) => (daysSchedule[k] || [])) : visibleCandidates}
                selectedIds={selectedIds}
                focusPoi={focusPoi}
                focusPoiId={focusPoiId}
                onMarkerClick={handleMarkerClick}
                daysSchedule={hasRoute ? daysSchedule : null}
                dayKeys={hasRoute ? dayKeys : []}
              />
            ) : (
              <div style={styles.mapPlaceholder}>No hay coordenadas del destino.</div>
            )}
          </div>
        </section>

      </div>
      <div style={styles.bottomBar}>
        <div style={styles.bottomLeft}>
          <span style={styles.bottomLabel}>Seleccionados:</span>{" "}
          <span style={styles.bottomValue}>{selectedIds.size}</span>
          {" · "}
          <span style={styles.bottomLabel}>Días:</span>{" "}
          <span style={styles.bottomValue}>{trip?.days}</span>
        </div>

        {hasRoute ? (
          <button
            type="button"
            style={styles.primaryButton}
            onClick={() => navigate(`/trip/${tripId}/dashboard`)}
          >
            Ver dashboard
          </button>
        ) : (
          <button
            type="button"
            disabled={busy || selectedIds.size === 0}
            onClick={generateOptimizedRoute}
            style={{
              ...styles.primaryButton,
              opacity: busy || selectedIds.size === 0 ? 0.5 : 1,
            }}
          >
            {busy ? "Generando..." : "Siguiente paso"}
          </button>
        )}
      </div>


    </AppShell>
  );
}

const styles = {
  layout: {
    display: "grid",
    gridTemplateColumns: "1.35fr 1fr",
    gap: 14,
    height: "100%",
    minHeight: 0
  },
  left: {
    border: "1px solid var(--border)",
    borderRadius: 12,
    padding: 12,
    background: "rgba(255,255,255,0.02)",
  },
  right: {
    border: "1px solid var(--border)",
    borderRadius: 12,
    padding: 12,
    background: "rgba(255,255,255,0.02)",
    minHeight: 420,
  },
  headerRow: {
    display: "flex",
    //justifyContent: "space-between",
    gap: 12,
    alignItems: "center",
    marginBottom: 10,
  },
  h2: {
    fontSize: 16,
    fontWeight: 700,
    color: "var(--text)",
  },
  small: {
    fontSize: 12,
    color: "var(--muted)",
    marginTop: 4,
  },
  button: {
    padding: "9px 10px",
    borderRadius: 10,
    border: "1px solid var(--border)",
    background: "rgba(255,255,255,0.06)",
    color: "var(--text)",
    fontWeight: 600,
  },
  error: {
    padding: 10,
    borderRadius: 10,
    border: "1px solid rgba(255,80,80,0.35)",
    background: "rgba(255,80,80,0.08)",
    color: "rgba(255,200,200,0.95)",
    fontSize: 13,
    marginBottom: 10,
  },
  empty: {
    padding: 12,
    borderRadius: 10,
    border: "1px solid var(--border)",
    color: "var(--muted)",
    fontSize: 13,
  },
  list: {
    listStyle: "none",
    padding: 0,
    margin: 0,
    display: "grid",
    gap: 10,
    maxHeight: "60vh",
    overflow: "auto",
  },
  item: {
  display: "grid",
  gridTemplateColumns: "36px 1fr",
  alignItems: "center",
  gap: 12,
  padding: 12,
  borderRadius: 12,
  border: "1px solid var(--border)",
  background: "rgba(0,0,0,0.18)",
  transition: "all 0.15s ease",   // 👈 NUEVO
},

  checkWrap: {
    display: "flex",
    alignItems: "flex-start",
    paddingTop: 4,
  },
  itemBody: { display: "grid", gap: 8 },
  itemTop: {
    display: "flex",
    flexDirection: "column",
    gap: 8,
  },
  name: { fontSize: 14, fontWeight: 700, color: "var(--text)" },
  meta: { display: "flex", flexWrap: "wrap", gap: 8 },
  pill: {
    fontSize: 12,
    color: "var(--muted)",
    border: "1px solid var(--border)",
    padding: "4px 8px",
    borderRadius: 999,
    background: "rgba(255,255,255,0.03)",
  },
  itemBottom: { display: "flex", justifyContent: "flex-end" },
  linkButton: {
    border: "1px solid var(--border)",
    background: "transparent",
    color: "var(--text)",
    padding: "6px 10px",
    borderRadius: 10,
    fontSize: 12,
  },
  mapPlaceholder: {
    marginTop: 10,
    border: "1px dashed var(--border)",
    borderRadius: 12,
    minHeight: 360,
    display: "grid",
    placeItems: "center",
    color: "var(--muted)",
    fontSize: 13,
  },
  checkbox: {
  width: 28,
  height: 28,
  borderRadius: 8,
  border: "1px solid var(--border)",
  background: "rgba(255,255,255,0.03)",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  cursor: "pointer",
  transition: "all 0.15s ease",
},

checkboxOn: {
  background: "rgba(255,255,255,0.12)",
  border: "1px solid rgba(255,255,255,0.25)",
},

checkmark: {
  fontSize: 16,
  lineHeight: 1,
  fontWeight: 800,
  transform: "translateY(-1px)",
},

mapBox: {
  marginTop: 10,
  borderRadius: 12,
  overflow: "hidden",
  border: "1px solid var(--border)",
  height: 420,
},

itemActive: {
  border: "1px solid rgba(255,255,255,0.35)",
  background: "rgba(255,255,255,0.08)",
  boxShadow: "0 0 0 3px rgba(255,255,255,0.08)",
  transform: "translateY(-1px)",
},

itemSelected: {
  border: "1px solid rgb(214, 42, 42)",
  background: "rgba(155, 30, 30, 0.44)",
},

bottomBar: {
  marginTop: 14,
  paddingTop: 12,
  borderTop: "1px solid var(--border)",
  display: "flex",
  alignItems: "center",
  justifyContent: "space-between",
  gap: 12,
},
bottomLeft: {
  color: "var(--muted)",
  fontSize: 13,
},
bottomLabel: {
  color: "var(--muted)",
},
bottomValue: {
  color: "var(--text)",
  fontWeight: 800,
},
primaryButton: {
  padding: "10px 12px",
  borderRadius: 10,
  border: "1px solid var(--border)",
  background: "rgba(255,255,255,0.10)",
  color: "var(--text)",
  cursor: "pointer",
  fontWeight: 700,
},



};
