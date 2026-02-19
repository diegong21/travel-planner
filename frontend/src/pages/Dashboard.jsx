import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import AppShell from "../components/AppShell";
import { apiFetch } from "../api/client";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

function haversineMeters(a, b) {
  const R = 6371000; // meters
  const toRad = (x) => (x * Math.PI) / 180;

  const lat1 = toRad(a.lat);
  const lat2 = toRad(b.lat);
  const dLat = toRad(b.lat - a.lat);
  const dLon = toRad(b.lon - a.lon);

  const s =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLon / 2) * Math.sin(dLon / 2);

  const c = 2 * Math.atan2(Math.sqrt(s), Math.sqrt(1 - s));
  return R * c;
}

function computeDashboard(state) {
  const trip = state?.trip || null;
  const schedule = state?.schedule || null;
  const byDay = schedule?.by_day || {};
  const dayKeys = Object.keys(byDay).sort((a, b) => Number(a) - Number(b));

  const poisTotal = dayKeys.reduce((acc, k) => acc + (byDay[k]?.length || 0), 0);

  const poisPerDay = dayKeys.map((k) => byDay[k]?.length || 0);
  const minPois = poisPerDay.length ? Math.min(...poisPerDay) : 0;
  const maxPois = poisPerDay.length ? Math.max(...poisPerDay) : 0;
  const avgPois = poisPerDay.length
    ? poisPerDay.reduce((a, b) => a + b, 0) / poisPerDay.length
    : 0;

  let totalMeters = 0;
  const metersByDay = {};
  const segmentsByDay = {};

  for (const day of dayKeys) {
    const stops = byDay[day] || [];
    let dayMeters = 0;
    const segs = [];

    for (let i = 0; i < stops.length - 1; i++) {
      const a = stops[i];
      const b = stops[i + 1];

      if (
        typeof a?.lat === "number" &&
        typeof a?.lon === "number" &&
        typeof b?.lat === "number" &&
        typeof b?.lon === "number"
      ) {
        const d = haversineMeters(a, b);
        dayMeters += d;
        segs.push(d);
      } else {
        segs.push(0);
      }
    }

    metersByDay[day] = dayMeters;
    segmentsByDay[day] = segs;
    totalMeters += dayMeters;
  }

  return {
    trip,
    schedule,
    byDay,
    dayKeys,
    poisTotal,
    poisPerDay,
    minPois,
    maxPois,
    avgPois,
    totalMeters,
    metersByDay,
    segmentsByDay,
  };
}

function fmtKm(meters) {
  const km = meters / 1000;
  return km >= 10 ? `${km.toFixed(1)} km` : `${km.toFixed(2)} km`;
}

export default function Dashboard() {
  const { tripId } = useParams();
  const navigate = useNavigate();

  const [state, setState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");
  const [selectedDay, setSelectedDay] = useState(null);

  const dash = useMemo(() => computeDashboard(state), [state]);

  const poisByDayData = useMemo(() => {
    return dash.dayKeys.map((k) => ({
      day: `D${k}`,
      pois: dash.byDay[k]?.length || 0,
    }));
  }, [dash.dayKeys, dash.byDay]);

  const distanceByDayData = useMemo(() => {
    return dash.dayKeys.map((k) => ({
      day: `D${k}`,
      km: (dash.metersByDay[k] || 0) / 1000,
    }));
  }, [dash.dayKeys, dash.metersByDay]);

  useEffect(() => {
    let mounted = true;

    async function run() {
      try {
        setLoading(true);
        setErr("");
        const data = await apiFetch(`/trip/${tripId}/state`);
        if (!mounted) return;

        setState(data);

        const keys = Object.keys(data?.schedule?.by_day || {}).sort(
          (a, b) => Number(a) - Number(b)
        );
        setSelectedDay(keys[0] || null);
      } catch (e) {
        if (!mounted) return;
        setErr(e?.message || "Error cargando el estado del viaje");
      } finally {
        if (!mounted) return;
        setLoading(false);
      }
    }

    run();
    return () => {
      mounted = false;
    };
  }, [tripId]);

  const trip = dash.trip;

  return (
    <AppShell
      title="Dashboard"
      subtitle={
        trip
          ? `${trip.destination} · ${trip.days} días · Ruta optimizada`
          : "Ruta optimizada"
      }
      fullHeight
    >
      <div style={styles.screen}>
        <div style={styles.container}>
          <div style={styles.topRow}>
            <button
              type="button"
              style={styles.secondaryButton}
              onClick={() => navigate(`/trip/${tripId}`)}
            >
              Volver a ruta
            </button>
          </div>

          {loading ? (
            <div style={styles.notice}>Cargando dashboard…</div>
          ) : err ? (
            <div style={styles.error}>{err}</div>
          ) : !dash.schedule ? (
            <div style={styles.notice}>
              Aún no hay una ruta optimizada. Vuelve a la ruta y genera el itinerario.
            </div>
          ) : (
            <div style={styles.grid}>
              {/* KPIs */}
              <div style={styles.kpis}>
                <div style={styles.kpiCard}>
                  <div style={styles.kpiLabel}>POIs totales</div>
                  <div style={styles.kpiValue}>{dash.poisTotal}</div>
                </div>
                <div style={styles.kpiCard}>
                  <div style={styles.kpiLabel}>POIs/día (min)</div>
                  <div style={styles.kpiValue}>{dash.minPois}</div>
                </div>
                <div style={styles.kpiCard}>
                  <div style={styles.kpiLabel}>POIs/día (max)</div>
                  <div style={styles.kpiValue}>{dash.maxPois}</div>
                </div>
                <div style={styles.kpiCard}>
                  <div style={styles.kpiLabel}>POIs/día (avg)</div>
                  <div style={styles.kpiValue}>{dash.avgPois.toFixed(1)}</div>
                </div>
                <div style={styles.kpiCard}>
                  <div style={styles.kpiLabel}>Distancia total estimada</div>
                  <div style={styles.kpiValue}>{fmtKm(dash.totalMeters)}</div>
                </div>
              </div>

              {/* Charts + Inspector */}
              <div style={styles.main}>
                <div style={styles.leftCol}>
                  <div style={styles.card}>
                    <div style={styles.cardTitle}>POIs por día</div>

                    <div style={{ width: "100%", height: 220 }}>
                      <ResponsiveContainer>
                        <BarChart data={poisByDayData} margin={{ top: 8, right: 10, left: 0, bottom: 8 }}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey="day" />
                          <YAxis allowDecimals={false} />
                          <Tooltip />
                          <Bar dataKey="pois" fill="#a0bce9" radius={[6, 6, 0, 0]}/>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div style={styles.card}>
                    <div style={styles.cardTitle}>Distancia estimada por día</div>

                    <div style={{ width: "100%", height: 220 }}>
                      <ResponsiveContainer>
                        <LineChart
                          data={distanceByDayData}
                          margin={{ top: 8, right: 10, left: 0, bottom: 8 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey="day" />
                          <YAxis
                            tickFormatter={(v) => `${v}`}
                            width={42}
                          />
                          <Tooltip
                            formatter={(value) => [`${Number(value).toFixed(2)} km`, "Distancia"]}
                          />
                          <Line
                            type="monotone"
                            dataKey="km"
                            stroke="#a0bce9"
                            strokeWidth={2}
                            dot={{ r: 4 }}
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>

                    <div style={styles.smallNote}>
                      Valores en km. (Estimación geométrica; no routing real.)
                    </div>
                  </div>
                </div>

                <div style={styles.rightCol}>
                  <div style={styles.card}>
                    <div style={styles.cardTitle}>Detalle por día</div>

                    <div style={styles.tabs}>
                      {dash.dayKeys.map((k) => (
                        <button
                          key={k}
                          type="button"
                          onClick={() => setSelectedDay(k)}
                          style={{
                            ...styles.tab,
                            ...(selectedDay === k ? styles.tabActive : {}),
                          }}
                        >
                          Día {k}
                        </button>
                      ))}
                    </div>

                    {!selectedDay ? (
                      <div style={styles.notice}>Selecciona un día.</div>
                    ) : (
                      <div style={styles.inspector}>
                        <div style={styles.inspectorMeta}>
                          <div>
                            <span style={styles.muted}>Paradas:</span>{" "}
                            <strong>{(dash.byDay[selectedDay] || []).length}</strong>
                          </div>
                          <div>
                            <span style={styles.muted}>Distancia:</span>{" "}
                            <strong>{fmtKm(dash.metersByDay[selectedDay] || 0)}</strong>
                          </div>
                        </div>

                        <div style={styles.list}>
                          {(dash.byDay[selectedDay] || []).map((p, idx) => {
                            const seg =
                              idx < (dash.segmentsByDay[selectedDay] || []).length
                                ? dash.segmentsByDay[selectedDay][idx]
                                : null;

                            return (
                              <div key={p.id} style={styles.row}>
                                <div style={styles.badge}>{idx + 1}</div>
                                <div style={styles.rowBody}>
                                  <div style={styles.rowTitle}>{p.name || "(sin nombre)"}</div>
                                  {seg !== null ? (
                                    <div style={styles.rowSub}>→ siguiente: {fmtKm(seg)}</div>
                                  ) : (
                                    <div style={styles.rowSub}>última parada</div>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

const styles = {
  screen: {
    display: "flex",
    flexDirection: "column",
    flex: 1,
    minHeight: "100%",
    height: "100%",
    overflow: "hidden"
  },
  container: {
    flex: 1,
    minHeight: 0,
    padding: "0 32px 24px 32px",
    display: "flex",
    maxHeight: "110vh",
    flexDirection: "column",
    height: "110vh",
    //margin: "0 auto",
    overflow: "hidden"
  },
  topRow: {
    display: "flex",
    justifyContent: "flex-start",
    marginBottom: 12,
    marginTop: 10
  },
  grid: {
    display: "grid",
    gap: 14,
    flex: 1,
    minHeight: 0,
    gridTemplateRows: "auto 1fr",
    height: "100vh",
    overflow: "hidden"
  },

  kpis: {
    display: "grid",
    gridTemplateColumns: "repeat(5, minmax(0, 1fr))",
    gap: 12,
  },
  kpiCard: {
    border: "1px solid var(--border)",
    borderRadius: 12,
    background: "rgba(0,0,0,0.18)",
    padding: 12,
    minHeight: 60,
    maxHeight: "12vh"
  },
  kpiLabel: { fontSize: 12, color: "var(--muted)" },
  kpiValue: { marginTop: 6, fontSize: 22, fontWeight: 800, color: "var(--text)" },
  kpiHint: { marginTop: 6, fontSize: 11, color: "var(--muted)" },

  main: {
    display: "grid",
    gap: 14,
    gridTemplateColumns: "1.35fr 1fr",
    felx: 1,
    minHeight: 0,
  },
  leftCol: { display: "grid", gap: 14, minHeight: 0 },
  rightCol: { display: "grid", gap: 14, minHeight: 0 },

  card: {
    border: "1px solid var(--border)",
    borderRadius: 12,
    background: "rgba(0,0,0,0.18)",
    padding: 12,
    minHeight: 0,
  },
  cardTitle: {
    fontSize: 13,
    fontWeight: 800,
    color: "var(--text)",
    marginBottom: 10,
  },

  tabs: { display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 10 },
  tab: {
    padding: "7px 10px",
    borderRadius: 999,
    border: "1px solid var(--border)",
    background: "rgba(255,255,255,0.02)",
    color: "var(--text)",
    cursor: "pointer",
    fontSize: 12,
    fontWeight: 700,
  },
  tabActive: { background: "rgba(255,255,255,0.10)" },

  inspector: {
    display: "flex",
    flexDirection: "column",
    gap: 10,
    minHeight: 0,
    flex: 1,        
  },
  inspectorMeta: {
    display: "flex",
    justifyContent: "space-between",
    gap: 12,
    fontSize: 12,
    color: "var(--text)",
  },
  list: {
    display: "grid",
    gap: 8,
    flex: 1,
    overflow: "auto",
    minHeight: 0,
    maxHeight: "60vh",
    paddingRight: 2,
  },
  row: {
    display: "flex",
    alignItems: "flex-start",
    gap: 10,
    padding: 10,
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
    marginTop: 1,
  },
  rowBody: { display: "grid", gap: 3 },
  rowTitle: { fontSize: 13, fontWeight: 800, color: "var(--text)" },
  rowSub: { fontSize: 12, color: "var(--muted)" },

  noteText: { fontSize: 12, color: "var(--muted)", lineHeight: 1.5 },

  notice: {
    padding: 12,
    borderRadius: 12,
    border: "1px solid var(--border)",
    background: "rgba(255,255,255,0.04)",
    color: "var(--text)",
    fontSize: 13,
  },
  error: {
    padding: 12,
    borderRadius: 12,
    border: "1px solid rgba(239,68,68,0.40)",
    background: "rgba(239,68,68,0.12)",
    color: "#fecaca",
    fontSize: 13,
  },
  secondaryButton: {
    padding: "10px 12px",
    borderRadius: 10,
    border: "1px solid var(--border)",
    background: "rgba(255,255,255,0.06)",
    color: "var(--text)",
    cursor: "pointer",
    fontWeight: 700,
  },
  smallNote: { marginTop: 8, fontSize: 12, color: "var(--muted)" },
  muted: { color: "var(--muted)" },
};
