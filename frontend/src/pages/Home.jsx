import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../api/client";

const INTERESTS = [
  { id: "arte", label: "Arte" },
  { id: "historia", label: "Historia" },
  { id: "gastronomia", label: "Gastronomía" },
  { id: "naturaleza", label: "Naturaleza" },
  { id: "ocio", label: "Ocio" },
  { id: "arquitectura", label: "Arquitectura" },
  { id: "compras", label: "Compras" },
  { id: "familia", label: "Familia" },
  { id: "miradores", label: "Miradores y paisajes" },
  { id: "vida_nocturna", label: "Vida nocturna" },
];

export default function Home() {
  const navigate = useNavigate();

  const [destination, setDestination] = useState("");
  const [days, setDays] = useState(3);
  const [selected, setSelected] = useState(["arte", "gastronomia"]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const selectedLabels = useMemo(() => {
    const map = new Map(INTERESTS.map((x) => [x.id, x.label]));
    return selected.map((id) => map.get(id) ?? id).join(", ");
  }, [selected]);

  function toggleInterest(id) {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  }

  async function onSubmit(e) {
    e.preventDefault();
    setError("");

    if (!destination.trim()) {
      setError("Introduce un destino.");
      return;
    }
    if (!Number(days) || Number(days) < 1) {
      setError("El número de días debe ser >= 1.");
      return;
    }

    try {
      setLoading(true);
      const data = await apiFetch("/trip/create", {
        method: "POST",
        body: JSON.stringify({
          destination: destination.trim(),
          days: Number(days),
          interests: selected,
        }),
      });

      navigate(`/trip/${data.trip_id}`);
    } catch (err) {
      setError(err.message || "Error creando el viaje.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <div style={{ marginBottom: 18 }}>
          <div style={styles.badge}>Travel Planner</div>
          <h1 style={styles.h1}>Planifica un viaje a tu medida</h1>
          <p style={styles.p}>
            Introduce destino, duración e intereses. Generaremos un viaje con puntos de
            interés para seleccionar y optimizar.
          </p>
        </div>

        <form onSubmit={onSubmit} style={styles.form}>
          <div style={styles.row}>
            <label style={styles.label}>
              Destino
              <input
                style={styles.input}
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                placeholder="Barcelona, España"
                autoFocus
              />
            </label>

            <label style={styles.label}>
              Días
              <input
                style={styles.input}
                type="number"
                min={1}
                value={days}
                onChange={(e) => setDays(e.target.value)}
              />
            </label>
          </div>

          <div>
            <div style={styles.label}>Intereses</div>
            <div style={styles.chips}>
              {INTERESTS.map((it) => {
                const active = selected.includes(it.id);
                return (
                  <button
                    key={it.id}
                    type="button"
                    onClick={() => toggleInterest(it.id)}
                    style={{
                      ...styles.chip,
                      ...(active ? styles.chipActive : {}),
                    }}
                  >
                    {it.label}
                  </button>
                );
              })}
            </div>
            <div style={styles.helper}>
              Seleccionados: <span style={styles.helperStrong}>{selectedLabels}</span>
            </div>
          </div>

          {error ? <div style={styles.error}>{error}</div> : null}

          <button type="submit" style={styles.cta} disabled={loading}>
            {loading ? "Generando..." : "Generar viaje"}
          </button>

          <div style={styles.footerNote}>
            Backend: <code>POST /trip/create</code>
          </div>
        </form>
      </div>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    display: "grid",
    placeItems: "center",
    padding: 18,
    background:
      "radial-gradient(1200px 600px at 20% 10%, rgba(99,102,241,0.25), transparent 60%), radial-gradient(900px 500px at 90% 30%, rgba(16,185,129,0.18), transparent 55%), #0b0f19",
    color: "#e5e7eb",
    fontFamily:
      'ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, "Apple Color Emoji", "Segoe UI Emoji"',
  },
  card: {
    width: "100%",
    maxWidth: 860,
    borderRadius: 18,
    padding: 24,
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.10)",
    boxShadow: "0 18px 40px rgba(0,0,0,0.35)",
    backdropFilter: "blur(10px)",
  },
  badge: {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "6px 10px",
    borderRadius: 999,
    border: "1px solid rgba(255,255,255,0.14)",
    background: "rgba(255,255,255,0.06)",
    fontSize: 12,
    letterSpacing: 0.4,
    textTransform: "uppercase",
  },
  h1: { margin: "12px 0 6px", fontSize: 34, lineHeight: 1.12 },
  p: { margin: 0, color: "rgba(229,231,235,0.78)", maxWidth: 720 },
  form: { display: "grid", gap: 16, marginTop: 18 },
  row: { display: "grid", gridTemplateColumns: "2fr 1fr", gap: 12 },
  label: { display: "grid", gap: 6, fontSize: 13, color: "rgba(229,231,235,0.85)" },
  input: {
    padding: "10px 12px",
    borderRadius: 12,
    border: "1px solid rgba(255,255,255,0.14)",
    background: "rgba(0,0,0,0.25)",
    color: "#e5e7eb",
    outline: "none",
  },
  chips: { display: "flex", flexWrap: "wrap", gap: 10, marginTop: 8 },
  chip: {
    padding: "8px 12px",
    borderRadius: 999,
    border: "1px solid rgba(255,255,255,0.14)",
    background: "rgba(255,255,255,0.06)",
    color: "#e5e7eb",
    cursor: "pointer",
  },
  chipActive: {
    border: "1px solid rgba(99,102,241,0.55)",
    background: "rgba(99,102,241,0.18)",
  },
  helper: { marginTop: 10, fontSize: 13, color: "rgba(229,231,235,0.70)" },
  helperStrong: { color: "rgba(229,231,235,0.92)" },
  error: {
    padding: 12,
    borderRadius: 12,
    border: "1px solid rgba(239,68,68,0.40)",
    background: "rgba(239,68,68,0.12)",
    color: "#fecaca",
    fontSize: 13,
  },
  cta: {
    padding: "12px 14px",
    borderRadius: 12,
    border: "1px solid rgba(255,255,255,0.14)",
    background: "rgba(255,255,255,0.10)",
    color: "#e5e7eb",
    cursor: "pointer",
    fontWeight: 600,
  },
  footerNote: {
    marginTop: 6,
    fontSize: 12,
    color: "rgba(229,231,235,0.55)",
  },
};
