# modulo8_preparacion_imagenes.py
# Módulo 8: Preparación del dataset visual (laptop, escritorio, impresora, otro)

import os
import random
import shutil
import tensorflow as tf
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIR_DATOS_BASE = os.path.join(BASE_DIR, "datos_imagenes")
TAM_IMAGEN = (224, 224)
TAM_LOTE = 32
EXTENSIONES = {".jpg", ".jpeg", ".png", ".bmp"}
AUTOTUNE = tf.data.AUTOTUNE

CLASES_ESPERADAS = ["escritorio", "impresora", "laptop"]
CLASE_OPCIONAL = "otro"
MIN_IMAGENES = 100


def limpiar_imagenes(directorio):
    eliminadas = 0
    for raiz, _, archivos in os.walk(directorio):
        for f in archivos:
            ruta = os.path.join(raiz, f)
            if os.path.splitext(f)[1].lower() not in EXTENSIONES:
                os.remove(ruta)
                eliminadas += 1
                continue
            try:
                with Image.open(ruta) as img:
                    img.verify()
            except Exception:
                os.remove(ruta)
                eliminadas += 1
    print(f"Imágenes inválidas eliminadas: {eliminadas}")


def verificar_estructura(origen=None, clases=CLASES_ESPERADAS, minimo=MIN_IMAGENES):
    origen = origen or os.path.join(DIR_DATOS_BASE, "crudo")
    if not os.path.isdir(origen):
        raise FileNotFoundError(f"No existe la carpeta {origen}")
    encontradas = sorted(d for d in os.listdir(origen) if os.path.isdir(os.path.join(origen, d)))
    faltantes = set(clases) - set(encontradas)
    if faltantes:
        raise FileNotFoundError(f"Faltan carpetas de clase: {sorted(faltantes)}")
    extra = set(encontradas) - set(clases) - {CLASE_OPCIONAL}
    if extra:
        raise ValueError(f"Carpetas no reconocidas: {sorted(extra)}")
    if CLASE_OPCIONAL not in encontradas:
        print("[Aviso] No hay clase 'otro': se usará umbral de confianza para rechazar fuera de dominio.")

    conteos = {}
    for c in encontradas:
        conteos[c] = sum(
            1 for f in os.listdir(os.path.join(origen, c))
            if os.path.splitext(f)[1].lower() in EXTENSIONES
        )
        estado = "OK" if conteos[c] >= minimo else f"INSUFICIENTE (mínimo sugerido {minimo})"
        print(f"{c:>12}: {conteos[c]:>5} imágenes  {estado}")
    if min(conteos.values()) < 20:
        raise ValueError("Hay clases con menos de 20 imágenes. El sistema usará modulo12 (ImageNet) mientras reúnes más datos.")
    return conteos


def dividir_dataset(origen=None, destino=DIR_DATOS_BASE, proporciones=(0.7, 0.15, 0.15), semilla=42):
    origen = origen or os.path.join(DIR_DATOS_BASE, "crudo")
    for nombre in ("train", "val", "test"):
        shutil.rmtree(os.path.join(destino, nombre), ignore_errors=True)

    random.seed(semilla)
    for clase in sorted(os.listdir(origen)):
        ruta_clase = os.path.join(origen, clase)
        if not os.path.isdir(ruta_clase):
            continue
        archivos = sorted(f for f in os.listdir(ruta_clase) if os.path.splitext(f)[1].lower() in EXTENSIONES)
        random.shuffle(archivos)
        n = len(archivos)
        n_tr, n_val = int(n * proporciones[0]), int(n * proporciones[1])
        particiones = {
            "train": archivos[:n_tr],
            "val": archivos[n_tr:n_tr + n_val],
            "test": archivos[n_tr + n_val:],
        }
        for nombre, lista in particiones.items():
            destino_clase = os.path.join(destino, nombre, clase)
            os.makedirs(destino_clase, exist_ok=True)
            for f in lista:
                shutil.copy2(os.path.join(ruta_clase, f), destino_clase)
        print(f"{clase:>12}: total={n} train={n_tr} val={n_val} test={n - n_tr - n_val}")


def cargar_particion(nombre, base=DIR_DATOS_BASE, shuffle=False):
    return tf.keras.utils.image_dataset_from_directory(
        os.path.join(base, nombre),
        image_size=TAM_IMAGEN,
        batch_size=TAM_LOTE,
        label_mode="int",
        shuffle=shuffle,
        seed=42,
    )


def cargar_datasets(base=DIR_DATOS_BASE):
    train = cargar_particion("train", base, shuffle=True)
    val = cargar_particion("val", base)
    test = cargar_particion("test", base)
    clases = train.class_names
    train = train.cache().shuffle(1000, seed=42)
    val = val.cache()
    return train, val, test, clases


def calcular_pesos_clase(clases, base=DIR_DATOS_BASE):
    conteos = [len(os.listdir(os.path.join(base, "train", c))) for c in clases]
    total = sum(conteos)
    return {i: total / (len(clases) * c) for i, c in enumerate(conteos) if c > 0}


def crear_aumentacion():
    return tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.1),
        tf.keras.layers.RandomZoom(0.15),
        tf.keras.layers.RandomTranslation(0.1, 0.1),
    ], name="aumentacion")


def obtener_preprocesamiento(arquitectura):
    if arquitectura == "resnet50":
        return tf.keras.applications.resnet50.preprocess_input
    return tf.keras.applications.efficientnet.preprocess_input


if __name__ == "__main__":
    crudo = os.path.join(DIR_DATOS_BASE, "crudo")
    limpiar_imagenes(crudo)
    verificar_estructura(crudo)
    dividir_dataset(crudo, DIR_DATOS_BASE)