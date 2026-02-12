const BASE_URL = "http://127.0.0.1:8000";

export async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const contentType = res.headers.get("content-type") || "";
  const payload = contentType.includes("application/json")
    ? await res.json().catch(() => ({}))
    : await res.text().catch(() => "");

  if (!res.ok) {
    const msg =
      (payload && payload.detail) ||
      (typeof payload === "string" && payload.slice(0, 200)) ||
      "Error en la API";
    throw new Error(msg);
  }

  return payload;
}
