import { fetchInfo, fetchDownload, getProxyUrl } from './api.js';
import { saveHistory, getHistory, clearHistory } from './history.js';
import { toggleLoading, setPreviewData, hidePreview, updateFormatSelection, renderHistoryList, addProgressCard } from './ui.js';

let currentVideoData = null;
let currentFormat = "Video";
let downloadCounter = 0;

document.addEventListener("DOMContentLoaded", () => {
    initEvents();
    refreshHistory();
});

function initEvents() {
    document.getElementById("btn-search").addEventListener("click", loadVideo);
    document.getElementById("btn-download").addEventListener("click", startDownload);
    
    document.getElementById("url-input").addEventListener("keydown", (e) => {
        if (e.key === "Enter") loadVideo();
    });
    
    document.getElementById("type-video").addEventListener("click", () => setFormat("Video"));
    document.getElementById("type-audio").addEventListener("click", () => setFormat("Audio"));
    
    // Tab switching logic
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", (e) => {
            document.querySelectorAll(".tab-btn").forEach(b => {
                b.classList.remove("text-white", "border-red-500");
                b.classList.add("text-slate-400", "border-transparent");
            });
            const target = e.currentTarget;
            target.classList.remove("text-slate-400", "border-transparent");
            target.classList.add("text-white", "border-red-500");

            document.querySelectorAll(".tab-content").forEach(content => {
                content.classList.add("hidden");
            });
            document.getElementById(target.dataset.target).classList.remove("hidden");
        });
    });

    document.getElementById("btn-clear-history").addEventListener("click", () => {
        if (confirm("Confirmar eliminación del historial")) {
            clearHistory();
            refreshHistory();
        }
    });
}

async function loadVideo() {
    const url = document.getElementById("url-input").value.trim();
    if (!url) {
        alert("Ingrese una URL válida");
        return;
    }

    toggleLoading("btn-search", true, '<i class="fa-solid fa-search mr-2"></i> Buscar');

    try {
        const data = await fetchInfo(url);
        currentVideoData = data;
        setPreviewData(data);
        document.getElementById("downloads-queue").innerHTML = "";
    } catch (err) {
        alert(err.message);
        hidePreview();
    } finally {
        toggleLoading("btn-search", false, '<i class="fa-solid fa-search mr-2"></i> Buscar');
    }
}

async function startDownload() {
    const url = document.getElementById("url-input").value.trim();
    const quality = document.getElementById("quality-select").value;

    toggleLoading("btn-download", true, '<i class="fa-solid fa-server fa-beat mr-2"></i> Procesando en servidor...');

    try {
        const data = await fetchDownload(url, currentFormat, quality);
        
        const title = currentVideoData?.title || data.title || "Video";
        const thumbnail = currentVideoData?.thumbnail || "";

        hidePreview();

        const proxyUrl = getProxyUrl(data.id);
        downloadCounter++;
        addProgressCard(downloadCounter, title, thumbnail);

        // Activar descarga nativa en el navegador
        const a = document.createElement("a");
        a.href = proxyUrl;
        a.download = `${title.replace(/[/\\?%*:|"<>]/g, '-')}.${data.ext}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);

        saveHistory({
            title,
            thumbnail,
            url,
            type: currentFormat,
            quality: currentFormat === "Video" ? quality : "Audio",
            date: new Date().toLocaleString()
        });
        refreshHistory();

    } catch (err) {
        alert(err.message);
    } finally {
        toggleLoading("btn-download", false, '<i class="fa-solid fa-download mr-2"></i> Descargar');
    }
}

function setFormat(format) {
    currentFormat = format;
    updateFormatSelection(format);
}

function refreshHistory() {
    renderHistoryList(getHistory(), "history-list");
}
