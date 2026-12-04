# api_flask.py
# API REST Flask para inferencia multimodal con validación HTTP y telemetría JSONL

import base64
import binascii
import json
import logging
import os
import time
from datetime import datetime, timezone
from flask import Flask, jsonify, request

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
from agente_inteligente import AgenteHibridoTI

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIR_LOGS = os.path.join(BASE_DIR, "logs")
os.makedirs(DIR_LOGS, exist_ok=True)
RUTA_EVENTOS = os.path.join(DIR_LOGS, "telemetria_api.jsonl")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(DIR_LOGS, "servidor.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

MAX_TAM_IMAGEN_BYTES = 8 * 1024 * 1024  # 8 MB

app = Flask(__name__)
agente = AgenteHibridoTI()

METRICAS = {
    "inicio_servidor": datetime.now(timezone.utc).isoformat(),
    "total_peticiones": 0,
    "peticiones_exitosas": 0,
    "errores_cliente_4xx": 0,
    "errores_servidor_5xx": 0,
    "latencias_ms": [],
    "conteo_intenciones": {},
    "conteo_clases_visuales": {},
}


def registrar_evento(tipo: str, latencia_ms: float, detalle: dict):
    METRICAS["latencias_ms"].append(latencia_ms)
    if len(METRICAS["latencias_ms"]) > 500:
        METRICAS["latencias_ms"].pop(0)
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tipo": tipo,
        "latencia_ms": round(latencia_ms, 2),
        **detalle,
    }
    try:
        with open(RUTA_EVENTOS, "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    except OSError as e:
        logging.warning(f"No se pudo escribir telemetría: {e}")


@app.errorhandler(404)
def ruta_no_encontrada(_e):
    return jsonify({"error": "Endpoint no encontrado en la API REST."}), 404


@app.errorhandler(405)
def metodo_no_permitido(_e):
    return jsonify({"error": "Método HTTP no permitido para este endpoint."}), 405


@app.route("/api/v1/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "nlp_cargado": agente.clasificador_texto is not None,
        "vision_cargada": agente.clasificador_imagen is not None,
        "modelo_visual": getattr(agente.clasificador_imagen, "origen_modelo", "ninguno"),
        "sesiones_activas": len(agente.sesiones),
    }), 200


@app.route("/api/v1/metrics", methods=["GET"])
def obtener_metricas():
    lat = METRICAS["latencias_ms"]
    promedio = round(sum(lat) / len(lat), 2) if lat else 0.0
    return jsonify({
        **METRICAS,
        "latencia_promedio_ms": promedio,
        "muestras_latencia": len(lat),
    }), 200


@app.route("/api/v1/interactuar", methods=["POST"])
def interactuar():
    t0 = time.perf_counter()
    METRICAS["total_peticiones"] += 1

    try:
        session_id = "anonimo"
        texto = ""
        imagen_bytes = None

        if request.content_type and "multipart/form-data" in request.content_type:
            session_id = request.form.get("session_id", "anonimo")
            texto = request.form.get("texto", "")
            archivo = request.files.get("imagen")
            if archivo and archivo.filename:
                imagen_bytes = archivo.read()
        else:
            datos = request.get_json(silent=True)
            if datos is None:
                METRICAS["errores_cliente_4xx"] += 1
                return jsonify({"error": "Cuerpo JSON inválido o ausente."}), 400
            session_id = str(datos.get("session_id", "anonimo"))
            texto = str(datos.get("texto", ""))
            img_b64 = datos.get("imagen_base64")
            if img_b64:
                try:
                    imagen_bytes = base64.b64decode(img_b64, validate=True)
                except binascii.Error:
                    raise ValueError("La codificación base64 de la imagen es inválida.")

        if not texto.strip() and imagen_bytes is None:
            METRICAS["errores_cliente_4xx"] += 1
            return jsonify({"error": "Debes ingresar un mensaje de texto o adjuntar una imagen."}), 400

        if imagen_bytes is not None:
            if len(imagen_bytes) == 0:
                METRICAS["errores_cliente_4xx"] += 1
                return jsonify({"error": "El archivo de imagen está vacío (0 bytes)."}), 400
            if len(imagen_bytes) > MAX_TAM_IMAGEN_BYTES:
                METRICAS["errores_cliente_4xx"] += 1
                return jsonify({"error": "La imagen excede el tamaño máximo permitido de 8 MB."}), 413

        resultado = agente.percibir_y_actuar(session_id=session_id, texto=texto, imagen_bytes=imagen_bytes)
        latencia = (time.perf_counter() - t0) * 1000
        resultado["latencia_ms"] = round(latencia, 2)

        METRICAS["peticiones_exitosas"] += 1
        if resultado["intencion"]:
            i = resultado["intencion"]
            METRICAS["conteo_intenciones"][i] = METRICAS["conteo_intenciones"].get(i, 0) + 1
        if imagen_bytes and resultado.get("resultado_visual"):
            c = resultado["resultado_visual"]["clase"]
            METRICAS["conteo_clases_visuales"][c] = METRICAS["conteo_clases_visuales"].get(c, 0) + 1

        registrar_evento("interaccion", latencia, {
            "session_id": session_id[:8],
            "modo_agente": resultado["modo_agente"],
            "intencion": resultado["intencion"],
            "con_imagen": imagen_bytes is not None,
        })
        return jsonify(resultado), 200

    except ValueError as ve:
        METRICAS["errores_cliente_4xx"] += 1
        logging.warning(f"Validación rechazada (400): {ve}")
        return jsonify({"error": str(ve)}), 400
    except Exception:
        METRICAS["errores_servidor_5xx"] += 1
        logging.exception("Error inesperado en /api/v1/interactuar")
        return jsonify({
            "error": "No fue posible completar la operación en el servidor de inferencia. Intenta de nuevo o llama al 52-666-666."
        }), 500


@app.route("/api/v1/sesion/reiniciar", methods=["POST"])
def reiniciar():
    datos = request.get_json(silent=True) or {}
    agente.reiniciar_sesion(str(datos.get("session_id", "anonimo")))
    return jsonify({"status": "sesion_reiniciada"}), 200


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto, debug=False)