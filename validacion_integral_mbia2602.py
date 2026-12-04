# validacion_integral_mbia2602.py
# Pruebas funcionales, métricas del chatbot, concurrencia y auditoría ética de privacidad

import base64
from concurrent.futures import ThreadPoolExecutor
import io
import json
import os
import statistics
import time
import requests
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
API = os.environ.get("FLASK_API_URL", "http://127.0.0.1:5000")
DIR_RESULTADOS = os.path.join(BASE_DIR, "resultados")
os.makedirs(DIR_RESULTADOS, exist_ok=True)


def crear_imagen_prueba(formato="JPEG", tam=(224, 224), color=(90, 120, 150)):
    buf = io.BytesIO()
    Image.new("RGB", tam, color=color).save(buf, format=formato)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def ejecutar_suite():
    sid = "eval-rubrica-mbia2602"
    requests.post(f"{API}/api/v1/sesion/reiniciar", json={"session_id": sid}, timeout=5)

    turnos_chatbot = [
        {"id": "CB-01", "texto": "hola buen día", "esperada": "saludo"},
        {"id": "CB-02", "texto": "¿a qué hora abren la tienda?", "esperada": "horario"},
        {"id": "CB-03", "texto": "¿dónde están sus oficinas?", "esperada": "ubicacion"},
        {"id": "CB-04", "texto": "¿reparan laptops y venden impresoras?", "esperada": "servicios"},
        {"id": "CB-05", "texto": "¿qué funciones tienes?", "esperada": "ayuda"},
        {"id": "CB-06", "texto": "quiero hablar con un asesor humano", "esperada": "contacto"},
        {"id": "CB-07", "texto": "muchas gracias, adiós", "esperada": "despedida"},
    ]

    aciertos_intencion = 0
    latencias_texto = []
    detalle_pruebas = []

    for t in turnos_chatbot:
        r = requests.post(f"{API}/api/v1/interactuar", json={"session_id": sid, "texto": t["texto"]}, timeout=10)
        d = r.json()
        ok = (r.status_code == 200) and (d.get("intencion") == t["esperada"])
        aciertos_intencion += int(ok)
        latencias_texto.append(d.get("latencia_ms", 0.0))
        detalle_pruebas.append({
            "id": t["id"],
            "entrada": t["texto"],
            "http": r.status_code,
            "intencion_obtenida": d.get("intencion"),
            "modo_agente": d.get("modo_agente"),
            "latencia_ms": d.get("latencia_ms"),
            "resultado": "PASS" if ok else "FAIL",
        })

    casos_especiales = [
        ("PF-08 Inferencia Visual + Traza IA",
         {"session_id": sid, "texto": "¿qué servicios aplican?", "imagen_base64": crear_imagen_prueba()}, 200),
        ("PF-09 Validación Payload Vacío (HTTP 400)",
         {"session_id": sid, "texto": "   "}, 400),
        ("PF-10 Archivo Corrupto No-Imagen (HTTP 400)",
         {"session_id": sid, "imagen_base64": base64.b64encode(b"archivo_corrupto").decode()}, 400),
    ]

    for nombre, payload, codigo_esp in casos_especiales:
        r = requests.post(f"{API}/api/v1/interactuar", json=payload, timeout=25)
        d = r.json()
        tiene_traza = bool(d.get("traza_coordinacion")) if r.status_code == 200 else True
        ok = (r.status_code == codigo_esp) and tiene_traza
        detalle_pruebas.append({
            "id": nombre.split()[0],
            "escenario": nombre,
            "http": r.status_code,
            "latencia_ms": d.get("latencia_ms"),
            "traza_presente": tiene_traza,
            "resultado": "PASS" if ok else "FAIL",
        })

    sid_esc = "eval-escalamiento"
    modo_final = ""
    for ruido in ["zxqwk 111", "blarg qwerty", "xyz sin sentido"]:
        r_esc = requests.post(f"{API}/api/v1/interactuar", json={"session_id": sid_esc, "texto": ruido}, timeout=10)
        modo_final = r_esc.json().get("modo_agente", "")
    detalle_pruebas.append({
        "id": "PF-11",
        "escenario": "Escalamiento automático tras 3 bajas confianzas",
        "modo_obtenido": modo_final,
        "resultado": "PASS" if modo_final == "escalamiento_frustracion" else "FAIL",
    })

    def peticion_concurrente(i):
        t0 = time.perf_counter()
        resp = requests.post(
            f"{API}/api/v1/interactuar",
            json={"session_id": f"conc-{i}", "texto": "¿cuál es su horario de atención?"},
            timeout=15,
        )
        return resp.status_code, (time.perf_counter() - t0) * 1000

    with ThreadPoolExecutor(max_workers=10) as pool:
        res_conc = list(pool.map(peticion_concurrente, range(10)))

    codigos_conc = [c for c, _ in res_conc]
    tiempos_conc = [ms for _, ms in res_conc]

    dir_logs = os.path.join(BASE_DIR, "logs")
    imgs_guardadas = [
        f for f in os.listdir(dir_logs) if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ] if os.path.isdir(dir_logs) else []

    resumen = {
        "metricas_chatbot": {
            "exactitud_intencion_conversacional": round(aciertos_intencion / len(turnos_chatbot), 4),
            "escalamiento_frustracion_operativo": modo_final == "escalamiento_frustracion",
            "latencia_texto_media_ms": round(statistics.mean(latencias_texto), 2),
        },
        "prueba_concurrencia_10_hilos": {
            "solicitudes_exitosas": codigos_conc.count(200),
            "total_solicitudes": 10,
            "latencia_concurrente_media_ms": round(statistics.mean(tiempos_conc), 2),
            "latencia_concurrente_max_ms": round(max(tiempos_conc), 2),
        },
        "verificacion_etica_privacidad": {
            "imagenes_retenidas_en_servidor": len(imgs_guardadas),
            "cumple_procesamiento_efimero_ram": len(imgs_guardadas) == 0,
        },
        "casos_ejecutados": detalle_pruebas,
    }

    ruta_salida = os.path.join(DIR_RESULTADOS, "evidencia_validacion_integrada.json")
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=2, ensure_ascii=False)

    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    print(f"\nReporte guardado en: {ruta_salida}")


if __name__ == "__main__":
    ejecutar_suite()