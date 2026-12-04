# modulo7_clasificador_intenciones.py
# Módulo 7: Entrenamiento, validación cruzada y uso del clasificador de intenciones

import json
import os
import joblib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import (
    accuracy_score, f1_score, classification_report,
    confusion_matrix, ConfusionMatrixDisplay
)
from modulo5_preprocesamiento_texto import PreprocesadorTexto
from modulo6_datos_intenciones import obtener_datos

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIR_MODELOS = os.path.join(BASE_DIR, "modelos")
DIR_RESULTADOS = os.path.join(BASE_DIR, "resultados")
RUTA_MODELO = os.path.join(DIR_MODELOS, "clasificador_intenciones.joblib")


def construir_pipeline(clasificador, representacion="tfidf"):
    pre = PreprocesadorTexto(metodo="stemming")
    params = dict(tokenizer=pre.procesar, lowercase=False, token_pattern=None, ngram_range=(1, 2))
    if representacion == "tfidf":
        vectorizador = TfidfVectorizer(sublinear_tf=True, **params)
    else:
        vectorizador = CountVectorizer(**params)
    return Pipeline([("vectorizador", vectorizador), ("clasificador", clasificador)])


def candidatos():
    return {
        "NaiveBayes + BoW": construir_pipeline(MultinomialNB(alpha=0.5), "bow"),
        "NaiveBayes + TF-IDF": construir_pipeline(MultinomialNB(alpha=0.5), "tfidf"),
        "SVM + TF-IDF": construir_pipeline(CalibratedClassifierCV(LinearSVC(C=1.0), cv=3), "tfidf"),
    }


def guardar_matriz(y_true, y_pred, etiquetas, titulo, ruta):
    cm = confusion_matrix(y_true, y_pred, labels=etiquetas)
    fig, ax = plt.subplots(figsize=(8, 7))
    ConfusionMatrixDisplay(cm, display_labels=etiquetas).plot(
        ax=ax, cmap="Blues", xticks_rotation=45, colorbar=False
    )
    ax.set_title(titulo)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close(fig)


def entrenar_y_evaluar():
    os.makedirs(DIR_MODELOS, exist_ok=True)
    os.makedirs(DIR_RESULTADOS, exist_ok=True)

    X, y = obtener_datos()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    resumen = {}
    for nombre, pipe in candidatos().items():
        f1_cv = cross_val_score(pipe, X_tr, y_tr, cv=cv, scoring="f1_macro")
        pipe.fit(X_tr, y_tr)
        y_pred = pipe.predict(X_te)
        resumen[nombre] = {
            "f1_macro_cv_media": float(f1_cv.mean()),
            "f1_macro_cv_std": float(f1_cv.std()),
            "accuracy_test": float(accuracy_score(y_te, y_pred)),
            "f1_macro_test": float(f1_score(y_te, y_pred, average="macro")),
        }
        print(f"\n=== {nombre} ===")
        print(f"F1-macro CV: {f1_cv.mean():.4f} ± {f1_cv.std():.4f}")
        print(classification_report(y_te, y_pred, digits=4, zero_division=0))

    mejor = max(resumen, key=lambda k: (resumen[k]["f1_macro_cv_media"], resumen[k]["f1_macro_test"]))
    print(f"\n>> Mejor modelo seleccionado: {mejor}")

    pipe = candidatos()[mejor]
    pipe.fit(X_tr, y_tr)
    etiquetas = sorted(set(y))
    guardar_matriz(
        y_te, pipe.predict(X_te), etiquetas, f"Intenciones - {mejor}",
        os.path.join(DIR_RESULTADOS, "matriz_confusion_intenciones.png")
    )

    pipe_final = candidatos()[mejor]
    pipe_final.fit(X, y)
    joblib.dump(pipe_final, RUTA_MODELO)

    with open(os.path.join(DIR_RESULTADOS, "metricas_intenciones.json"), "w", encoding="utf-8") as f:
        json.dump({"modelos": resumen, "seleccionado": mejor}, f, indent=2, ensure_ascii=False)
    print(f"Modelo guardado exitosamente en: {RUTA_MODELO}")


class ClasificadorIntenciones:
    def __init__(self, ruta=RUTA_MODELO):
        if not os.path.isfile(ruta):
            raise FileNotFoundError(f"No existe el modelo NLP en {ruta}. Ejecuta modulo7 primero.")
        self.modelo = joblib.load(ruta)

    def predecir(self, texto: str):
        probs = self.modelo.predict_proba([texto])[0]
        i = int(np.argmax(probs))
        return str(self.modelo.classes_[i]), float(probs[i])


if __name__ == "__main__":
    entrenar_y_evaluar()