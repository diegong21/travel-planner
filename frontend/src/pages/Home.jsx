import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../api/client";
import AppShell from "../components/AppShell";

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
  const [selected, setSelected] = useState(["arte", "historia"]);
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
    if (!Number(days) || Number(days) < 1 || Number(days) > 7) {
      setError("El número de días debe ser entre 1 y 7.");
      return;
    }
    if (!selected || selected.length === 0) {
      setError("Selecciona al menos un interés.");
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
    <AppShell
      title="Travel Planner"
      subtitle="Crea un viaje indicando destino, días e intereses."
    >
      <div style={{ display: "grid", gap: 14 }}>
        <div>
          <h1 style={styles.h1}>Planifica un viaje a tu medida</h1>
          <p style={styles.p}>
            Genera un viaje, revisa puntos de interés y optimiza la ruta por días.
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
              Seleccionados:{" "}
              <span style={styles.helperStrong}>{selectedLabels || "—"}</span>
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
    </AppShell>
  );
}

const styles = {
  h1: { margin: 0, fontSize: 28, lineHeight: 1.15, color: "var(--text)" },
  p: { margin: "8px 0 0", color: "var(--muted)", fontSize: 14, maxWidth: 700 },

  form: { display: "grid", gap: 14 },
  row: { display: "grid", gridTemplateColumns: "2fr 1fr", gap: 12 },

  label: { display: "grid", gap: 6, fontSize: 13, color: "var(--muted)" },

  input: {
    padding: "10px 12px",
    borderRadius: 10,
    border: "1px solid var(--border)",
    background: "#0f1116",
    color: "var(--text)",
    outline: "none",
  },

  chips: { display: "flex", flexWrap: "wrap", gap: 8, marginTop: 6 },

  chip: {
    padding: "7px 10px",
    borderRadius: 999,
    border: "1px solid var(--border)",
    background: "transparent",
    color: "var(--text)",
    cursor: "pointer",
    fontSize: 13,
  },
  chipActive: {
    background: "rgba(255,255,255,0.08)",
    border: "1px solid rgba(255,255,255,0.22)",
  },

  helper: { marginTop: 10, fontSize: 12, color: "var(--muted)" },
  helperStrong: { color: "var(--text)" },

  error: {
    padding: 12,
    borderRadius: 10,
    border: "1px solid rgba(255,80,80,0.35)",
    background: "rgba(255,80,80,0.08)",
    color: "rgba(255,200,200,0.95)",
    fontSize: 13,
  },

  cta: {
    padding: "10px 12px",
    borderRadius: 10,
    border: "1px solid var(--border)",
    background: "rgba(255,255,255,0.06)",
    color: "var(--text)",
    cursor: "pointer",
    fontWeight: 600,
  },

  footerNote: {
    marginTop: 4,
    fontSize: 12,
    color: "var(--muted)",
  },
};
