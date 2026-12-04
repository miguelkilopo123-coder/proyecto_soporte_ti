# modulo11_clasificador_imagen.py
# Módulo 11: Servicio de inferencia con la CNN propia (.keras) sobre bytes o rutas

import io
import json
import os
import numpy as np
from PIL import Image, UnidentifiedImageError
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_MODELO = os.path.join(BASE_DIR, "modelos", "clasificador_imagenes.keras")
RUTA_META = os.path.join(BASE_DIR, "modelos", "clasificador_imagenes_meta.json")

NOMBRES = {
    "laptop": "una laptop (computadora portátil)",
    "escritorio": "una computadora de escritorio",
    "impresora": "una impresora",
    "otro": "un objeto fuera del catálogo de cómputo",
}

CORTOS = {
    "laptop": "Laptop",
    "escritorio": "PC de Escritorio",
    "impresora": "Impresora",
    "otro": "Otro objeto",
}

SUGERENCIAS = {
    "laptop": "Ofrecemos cambio de pantalla, batería, teclado, ampliación de RAM/SSD y mantenimiento térmico.",
    "escritorio": "Realizamos limpieza interna, actualización de fuente/GPU/almacenamiento y diagnóstico de placa madre.",
    "impresora": "Brindamos limpieza de cabezales, mantenimiento de rodillos, configuración en red y venta de consumibles.",
    "otro": "Solo diagnostico laptops, computadoras de escritorio e impresoras.",
}


class ClasificadorImagen:
    def __init__(self, ruta_modelo=RUTA_MODELO, ruta_meta=RUTA_META, umbral=0.60):
        if not (os.path.isfile(ruta_modelo) and os.path.isfile(ruta_meta)):
            raise FileNotFoundError("Modelo visual (.keras) o metadatos JSON no disponibles.")
        with open(ruta_meta, "r", encoding="utf-8") as f:
            meta = json.load(f)
        self.clases = meta["clases"]
        self.arquitectura = meta.get("arquitectura", "efficientnet")
        self.tam_imagen = tuple(meta.get("tam_imagen", [224, 224]))
        self.umbral = umbral
        self.modelo = tf.keras.models.load_model(ruta_modelo)
        self.origen_modelo = f"CNN Propia ({self.arquitectura})"

    def _preprocesar_pil(self, img: Image.Image):
        img = img.convert("RGB").resize(self.tam_imagen)
        arr = np.expand_dims(np.array(img, dtype=np.float32), axis=0)
        if self.arquitectura == "resnet50":
            return tf.keras.applications.resnet50.preprocess_input(arr)
        return tf.keras.applications.efficientnet.preprocess_input(arr)

    def predecir(self, entrada):
        try:
            img = Image.open(io.BytesIO(entrada)) if isinstance(entrada, (bytes, bytearray)) else Image.open(entrada)
            tensor = self._preprocesar_pil(img)
        except (UnidentifiedImageError, OSError) as e:
            raise ValueError(f"El archivo enviado no es una imagen JPG/PNG válida: {e}")

        probs = self.modelo.predict(tensor, verbose=0)[0]
        orden = np.argsort(probs)[::-1]
        top = [(str(self.clases[i]), float(probs[i])) for i in orden]
        clase_top, conf_top = top[0]
        return {
            "clase": clase_top,
            "confianza": conf_top,
            "confiable": conf_top >= self.umbral,
            "es_equipo": clase_top in ("laptop", "escritorio", "impresora"),
            "top": top[:3],
            "modelo_usado": self.origen_modelo,
        }

    @staticmethod
    def nombre(clase):
        return NOMBRES.get(clase, clase)

    @staticmethod
    def corto(clase):
        return CORTOS.get(clase, clase.capitalize())

    @staticmethod
    def sugerencia(clase):
        return SUGERENCIAS.get(clase, SUGERENCIAS["otro"])