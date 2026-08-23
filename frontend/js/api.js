const API_URL = "http://127.0.0.1:5000";

export async function fetchInfo(url) {
    const res = await fetch(`${API_URL}/api/info`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Error de conexión");
    return data;
}

export async function fetchDownload(url, type, quality) {
    const res = await fetch(`${API_URL}/api/download`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url, type, quality })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Error de conexión");
    return data;
}

export function getProxyUrl(id) {
    return `${API_URL}/api/proxy?id=${id}`;
}
