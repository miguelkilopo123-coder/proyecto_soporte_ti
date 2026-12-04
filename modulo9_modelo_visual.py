# modulo9_modelo_visual.py
# Módulo 9: Entrenamiento CNN por transferencia de aprendizaje (EfficientNetB0 / ResNet50)

import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras import layers
from modulo8_preparacion_imagenes import (
    cargar_datasets, crear_aumentacion, calcular_pesos_clase,
    obtener_preprocesamiento, TAM_IMAGEN, AUTOTUNE, BASE_DIR
)

ARQUITECTURA = "efficientnet"
DIR_MODELOS = os.path.join(BASE_DIR, "modelos")
DIR_RESULTADOS = os.path.join(BASE_DIR, "resultados")
RUTA_MODELO = os.path.join(DIR_MODELOS, "clasificador_imagenes.keras")
RUTA_META = os.path.join(DIR_MODELOS, "clasificador_imagenes_meta.json")


def obtener_base(arquitectura):
    forma = TAM_IMAGEN + (3,)
    if arquitectura == "resnet50":
        return tf.keras.applications.ResNet50(include_top=False, weights="imagenet", input_shape=forma)
    return tf.keras.applications.EfficientNetB0(include_top=False, weights="imagenet", input_shape=forma)


def construir_modelo(base, num_clases):
    base.trainable = False
    entradas = layers.Input(shape=TAM_IMAGEN + (3,))
    x = base(entradas, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    salidas = layers.Dense(num_clases, activation="softmax")(x)
    return tf.keras.Model(entradas, salidas)


def graficar_historial(historiales, ruta):
    met = {
        k: sum((h.history[k] for h in historiales), [])
        for k in ["accuracy", "val_accuracy", "loss", "val_loss"]
    }
    fin_fase1 = len(historiales[0].history["loss"])
    fig, ejes = plt.subplots(1, 2, figsize=(12, 4))
    for ax, (a, b, titulo) in zip(ejes, [("accuracy", "val_accuracy", "Accuracy"), ("loss", "val_loss", "Pérdida")]):
        ax.plot(met[a], label="entrenamiento")
        ax.plot(met[b], label="validación")
        ax.axvline(fin_fase1 - 0.5, linestyle="--", color="gray", label="inicio fine-tuning")
        ax.set_title(titulo)
        ax.set_xlabel("Época")
        ax.legend()
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close(fig)


def entrenar(arquitectura=ARQUITECTURA, epocas_fase1=10, epocas_fase2=10, capas_descongelar=20):
    os.makedirs(DIR_MODELOS, exist_ok=True)
    os.makedirs(DIR_RESULTADOS, exist_ok=True)

    train, val, _, clases = cargar_datasets()
    preprocesar = obtener_preprocesamiento(arquitectura)
    aumentacion = crear_aumentacion()

    train = train.map(
        lambda x, y: (preprocesar(aumentacion(x, training=True)), y),
        num_parallel_calls=AUTOTUNE
    ).prefetch(AUTOTUNE)
    val = val.map(lambda x, y: (preprocesar(x), y), num_parallel_calls=AUTOTUNE).prefetch(AUTOTUNE)

    base = obtener_base(arquitectura)
    modelo = construir_modelo(base, len(clases))
    pesos = calcular_pesos_clase(clases)

    checkpoint = tf.keras.callbacks.ModelCheckpoint(RUTA_MODELO, monitor="val_loss", save_best_only=True)
    early_stop = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True)

    # Fase 1: Extracción de características
    modelo.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )
    h1 = modelo.fit(train, validation_data=val, epochs=epocas_fase1, class_weight=pesos, callbacks=[early_stop, checkpoint])

    # Fase 2: Fine-tuning
    base.trainable = True
    for capa in base.layers[:-capas_descongelar]:
        capa.trainable = False
    for capa in base.layers:
        if isinstance(capa, layers.BatchNormalization):
            capa.trainable = False

    modelo.compile(
        optimizer=tf.keras.optimizers.Adam(1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )
    h2 = modelo.fit(train, validation_data=val, epochs=epocas_fase2, class_weight=pesos, callbacks=[early_stop, checkpoint])

    if not os.path.isfile(RUTA_MODELO):
        modelo.save(RUTA_MODELO)

    with open(RUTA_META, "w", encoding="utf-8") as f:
        json.dump(
            {"clases": clases, "arquitectura": arquitectura, "tam_imagen": list(TAM_IMAGEN)},
            f, indent=2, ensure_ascii=False
        )
    graficar_historial([h1, h2], os.path.join(DIR_RESULTADOS, "curvas_entrenamiento_visual.png"))
    print(f"Mejor modelo visual preservado en: {RUTA_MODELO}")


if __name__ == "__main__":
    entrenar()