# modulo10_evaluacion_visual.py
# Módulo 10: Evaluación del modelo visual sobre partición de prueba

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support,
    classification_report, confusion_matrix, ConfusionMatrixDisplay
)
from modulo8_preparacion_imagenes import cargar_particion, obtener_preprocesamiento, BASE_DIR
from modulo9_modelo_visual import RUTA_MODELO, RUTA_META, DIR_RESULTADOS


def evaluar():
    with open(RUTA_META, encoding="utf-8") as f:
        meta = json.load(f)
    clases = meta["clases"]
    modelo = tf.keras.models.load_model(RUTA_MODELO)
    preprocesar = obtener_preprocesamiento(meta["arquitectura"])
    test = cargar_particion("test")

    y_true, y_pred = [], []
    for x, y in test:
        probs = modelo.predict_on_batch(preprocesar(x))
        y_pred.extend(np.argmax(probs, axis=1))
        y_true.extend(y.numpy())

    metricas = {"accuracy": float(accuracy_score(y_true, y_pred))}
    for promedio in ["macro", "weighted"]:
        p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average=promedio, zero_division=0)
        metricas.update({
            f"precision_{promedio}": float(p),
            f"recall_{promedio}": float(r),
            f"f1_{promedio}": float(f1),
        })

    reporte = classification_report(y_true, y_pred, target_names=clases, digits=4, zero_division=0)
    print(json.dumps(metricas, indent=2))
    print(reporte)

    os.makedirs(DIR_RESULTADOS, exist_ok=True)
    with open(os.path.join(DIR_RESULTADOS, "metricas_visual.json"), "w", encoding="utf-8") as f:
        json.dump(metricas, f, indent=2)
    with open(os.path.join(DIR_RESULTADOS, "reporte_visual.txt"), "w", encoding="utf-8") as f:
        f.write(reporte)

    cm = confusion_matrix(y_true, y_pred)
    fig, ejes = plt.subplots(1, 2, figsize=(16, 7))
    ConfusionMatrixDisplay(cm, display_labels=clases).plot(
        ax=ejes[0], cmap="Blues", xticks_rotation=45, colorbar=False
    )
    ejes[0].set_title("Matriz de confusión (conteos)")
    cm_norm = cm.astype(float) / cm.sum(axis=1, keepdims=True).clip(min=1)
    ConfusionMatrixDisplay(cm_norm, display_labels=clases).plot(
        ax=ejes[1], cmap="Blues", xticks_rotation=45, colorbar=False, values_format=".2f"
    )
    ejes[1].set_title("Matriz de confusión (normalizada por clase real)")
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_RESULTADOS, "matriz_confusion_visual.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    evaluar()