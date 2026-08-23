const STORAGE_KEY = "ratatube_history";

export function saveHistory(item) {
    const history = getHistory();
    history.push(item);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
}

export function getHistory() {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
}

export function clearHistory() {
    localStorage.removeItem(STORAGE_KEY);
}
