# modulo12_clasificador_imagenet.py
# Módulo 12: Clasificador visual de respaldo con pesos ImageNet (MobileNetV2)

import io
import numpy as np
from PIL import Image, UnidentifiedImageError
import tensorflow as tf
from modulo11_clasificador_imagen import NOMBRES, CORTOS, SUGERENCIAS

MAPEO_IMAGENET = {
    "laptop": {"laptop", "notebook", "hand-held_computer"},
    "escritorio": {"desktop_computer", "monitor", "screen", "CRT_screen", "mouse", "computer_keyboard"},
    "impresora": {"printer", "photocopier"},
}


class ClasificadorImageNet:
    def __init__(self, umbral=0.35):
        self.umbral = umbral
        self.modelo = tf.keras.applications.MobileNetV2(weights="imagenet")
        self.origen_modelo = "MobileNetV2 (ImageNet)"

    def predecir(self, entrada):
        try:
            img = Image.open(io.BytesIO(entrada)) if isinstance(entrada, (bytes, bytearray)) else Image.open(entrada)
            img = img.convert("RGB").resize((224, 224))
        except (UnidentifiedImageError, OSError) as e:
            raise ValueError(f"El archivo enviado no es una imagen JPG/PNG válida: {e}")

        arr = np.expand_dims(np.array(img, dtype=np.float32), axis=0)
        arr = tf.keras.applications.mobilenet_v2.preprocess_input(arr)
        preds = self.modelo.predict(arr, verbose=0)
        decodificadas = tf.keras.applications.mobilenet_v2.decode_predictions(preds, top=10)[0]

        acumulado = {"laptop": 0.0, "escritorio": 0.0, "impresora": 0.0, "otro": 0.0}
        for _, etiqueta, prob in decodificadas:
            asignada = False
            for categoria, conjunto in MAPEO_IMAGENET.items():
                if etiqueta in conjunto:
                    acumulado[categoria] += float(prob)
                    asignada = True
                    break
            if not asignada:
                acumulado["otro"] += float(prob)

        total = sum(acumulado.values()) or 1.0
        normalizado = {k: v / total for k, v in acumulado.items()}
        top = sorted(normalizado.items(), key=lambda x: x[1], reverse=True)
        clase_top, conf_top = top[0]

        return {
            "clase": clase_top,
            "confianza": float(conf_top),
            "confiable": conf_top >= self.umbral,
            "es_equipo": clase_top in ("laptop", "escritorio", "impresora"),
            "top": [(c, float(p)) for c, p in top[:3]],
            "modelo_usado": self.origen_modelo,
        }

    nombre = staticmethod(lambda c: NOMBRES.get(c, c))
    corto = staticmethod(lambda c: CORTOS.get(c, c.capitalize()))
    sugerencia = staticmethod(lambda c: SUGERENCIAS.get(c, SUGERENCIAS["otro"]))