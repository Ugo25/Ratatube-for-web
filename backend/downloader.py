import os
import time
import uuid
import yt_dlp

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Cache en memoria con limite
MAX_CACHE = 100
video_cache = {}
active_downloads = {}

def _evict_cache(cache):
    while len(cache) > MAX_CACHE:
        oldest = next(iter(cache))
        del cache[oldest]

def cleanup_old_files():
    """Elimina archivos descargados hace más de 30 minutos."""
    now = time.time()
    for f in os.listdir(DOWNLOAD_DIR):
        path = os.path.join(DOWNLOAD_DIR, f)
        if os.path.isfile(path) and os.stat(path).st_mtime < now - 1800:
            try:
                os.remove(path)
            except OSError:
                pass

def get_video_info(url):
    """Extrae la información básica del video sin descargarlo."""
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "noplaylist": True,
        "js_runtimes": {"node": {}},
        "extractor_args": {"youtube": {"player_client": ["android"]}}
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        video_cache[url] = info
        _evict_cache(video_cache)
        return {
            "title": info.get("title", "Título desconocido"),
            "thumbnail": info.get("thumbnail", ""),
            "duration": info.get("duration_string", ""),
            "channel": info.get("channel", ""),
        }

def process_download(url, download_type, quality):
    """Descarga y procesa el video/audio según el formato y calidad elegidos."""
    cleanup_old_files()
    
    ydl_opts = {
        "quiet": True,
        "noplaylist": True,
        "js_runtimes": {"node": {}},
        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s"),
        "extractor_args": {"youtube": {"player_client": ["android"]}}
    }

    if download_type == "Video":
        ydl_opts["format"] = "bestvideo[ext=mp4][height<=720]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best"
        ydl_opts["merge_output_format"] = "mp4"
    else:
        if quality == "M4A_Original":
            ydl_opts["format"] = "bestaudio[ext=m4a]/bestaudio"
        else:
            ydl_opts["format"] = "bestaudio/best"
            kbps = quality.split("_")[1] if "_" in quality else "192"
            ydl_opts["postprocessors"] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': kbps,
            }]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "Video")
        filepath = ydl.prepare_filename(info)

        if download_type == "Video" and not filepath.endswith(".mp4"):
            filepath = filepath.rsplit(".", 1)[0] + ".mp4"
        elif download_type == "Audio" and quality.startswith("MP3"):
            filepath = filepath.rsplit(".", 1)[0] + ".mp3"

        if not os.path.exists(filepath):
            raise Exception("El servidor no pudo generar el archivo final.")

        dl_id = str(uuid.uuid4())
        ext = filepath.split(".")[-1]
        active_downloads[dl_id] = {
            "filepath": filepath,
            "title": title,
            "ext": ext
        }
        _evict_cache(active_downloads)
        return {"id": dl_id, "title": title, "ext": ext}

def get_download_file(dl_id):
    """Obtiene los datos del archivo asociado a una sesión de descarga."""
    return active_downloads.get(dl_id)
