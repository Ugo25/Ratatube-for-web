import os
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from downloader import get_video_info, process_download, get_download_file

# Configuramos Flask para que sirva los archivos estaticos de la carpeta frontend
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
app = Flask(__name__, static_folder=frontend_dir, static_url_path="")
CORS(app)

# Rate limiter: restringe peticiones por IP
limiter = Limiter(get_remote_address, app=app, default_limits=["60 per minute"])

@app.route("/")
def serve_index():
    """Sirve la interfaz web principal."""
    return app.send_static_file("index.html")

def is_valid_url(url):
    return "youtube.com" in url or "youtu.be" in url

ALLOWED_TYPES = ("Video", "Audio")
ALLOWED_QUALITIES = ("Best", "1080p", "720p", "480p", "MP3_320", "MP3_192", "MP3_128", "M4A_Original")

@app.route("/api/info", methods=["POST"])
@limiter.limit("10 per minute")
def api_info():
    """Obtiene la informacion de un video."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Cuerpo de la peticion invalido."}), 400
    url = data.get("url", "").strip()

    if not is_valid_url(url):
        return jsonify({"error": "Solo se admiten URLs de YouTube."}), 400

    try:
        info = get_video_info(url)
        return jsonify(info)
    except Exception as e:
        msg = str(e)
        if "Video unavailable" in msg:
            msg = "El video no esta disponible o es privado."
        return jsonify({"error": msg}), 400

@app.route("/api/download", methods=["POST"])
@limiter.limit("5 per minute")
def api_download():
    """Procesa e inicia la descarga de un video."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Cuerpo de la peticion invalido."}), 400
    url = data.get("url", "").strip()
    download_type = data.get("type", "Video")
    quality = data.get("quality", "Best")

    if not is_valid_url(url):
        return jsonify({"error": "Solo se admiten URLs de YouTube."}), 400
    if download_type not in ALLOWED_TYPES:
        return jsonify({"error": "Formato no valido."}), 400
    if quality not in ALLOWED_QUALITIES:
        return jsonify({"error": "Calidad no valida."}), 400

    try:
        result = process_download(url, download_type, quality)
        return jsonify(result)
    except Exception as e:
        msg = str(e)
        if "Video unavailable" in msg:
            msg = "El video no está disponible."
        return jsonify({"error": msg}), 400

@app.route("/api/proxy", methods=["GET"])
def proxy_download():
    """Sirve el archivo ya procesado al cliente."""
    dl_id = request.args.get("id")
    data = get_download_file(dl_id)
    
    if not data:
        return "Sesion de descarga invalida o caducada.", 404
        
    filepath = os.path.realpath(data["filepath"])
    allowed_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), "downloads"))
    
    if not filepath.startswith(allowed_dir + os.sep):
        return "Acceso denegado.", 403
    
    if not os.path.exists(filepath):
        return "El archivo ya no existe en el servidor.", 404
        
    try:
        return send_file(
            filepath,
            as_attachment=True,
            download_name=f"{data['title']}.{data['ext']}"
        )
    except Exception as e:
        return str(e), 500

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "app": "Ratatube API"})

if __name__ == "__main__":
    app.run(debug=False, port=5000)
