export default function AppShell({ title, subtitle, children, fullHeight = false }) {
  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <div>
          <div style={styles.title}>{title}</div>
          {subtitle ? <div style={styles.subtitle}>{subtitle}</div> : null}
        </div>
      </header>

      <main style={fullHeight ? styles.mainFull : styles.mainCentered}>
        <div style={fullHeight ? styles.panelFull : styles.panel}>{children}</div>
      </main>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    width: "100vw",
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
    background: "var(--bg)",
  },
  header: {
    padding: "18px 20px",
    borderBottom: "1px solid var(--border)",
  },
  title: {
    fontSize: 16,
    letterSpacing: 0.6,
    textTransform: "uppercase",
    color: "var(--accent)",
  },
  subtitle: {
    marginTop: 6,
    fontSize: 13,
    color: "var(--muted)",
  },
  main: {
    flex: 1,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    padding: 20,
    overflow: "hidden",
    height: "100%"
  },
  panel: {
    width: "100%",
    margin: "0 auto",
    maxWidth: "90%",
    background: "var(--panel)",
    border: "1px solid var(--border)",
    borderRadius: 14,
    padding: 24,
  },
};
