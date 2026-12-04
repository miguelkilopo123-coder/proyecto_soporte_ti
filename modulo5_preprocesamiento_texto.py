# modulo5_preprocesamiento_texto.py
# Módulo 5: Preprocesamiento lingüístico (normalización, stopwords selectivas y stemming)

import re
import unicodedata
import nltk
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer
from nltk.tokenize import word_tokenize


def _descargar_recursos():
    recursos = [
        ("punkt", "tokenizers/punkt"),
        ("punkt_tab", "tokenizers/punkt_tab"),
        ("stopwords", "corpora/stopwords"),
    ]
    for nombre, ruta in recursos:
        try:
            nltk.data.find(ruta)
        except LookupError:
            nltk.download(nombre, quiet=True)


_descargar_recursos()

PALABRAS_CONSERVAR = {"donde", "cuando", "como", "que", "cual", "quien", "no", "sin"}


def quitar_acentos(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c))


class PreprocesadorTexto:
    """metodo: 'stemming' (recomendado), 'lematizacion' (requiere spaCy) o 'ninguno'."""

    def __init__(self, metodo="stemming", conservar=PALABRAS_CONSERVAR):
        self.metodo = metodo
        self.stopwords = {quitar_acentos(p) for p in stopwords.words("spanish")} - set(conservar)
        self.stemmer = SnowballStemmer("spanish")
        self.nlp = None
        if metodo == "lematizacion":
            self._cargar_spacy()

    def _cargar_spacy(self):
        import spacy
        self.nlp = spacy.load("es_core_news_sm", disable=["parser", "ner"])

    def normalizar(self, texto: str, quitar_tildes: bool = True) -> str:
        texto = texto.lower()
        texto = re.sub(r"https?://\S+|\S+@\S+", " ", texto)
        texto = re.sub(r"\d+", " ", texto)
        if quitar_tildes:
            texto = quitar_acentos(texto)
            texto = re.sub(r"[^a-z\s]", " ", texto)
        else:
            texto = re.sub(r"[^a-záéíóúüñ\s]", " ", texto)
        return re.sub(r"\s+", " ", texto).strip()

    def tokenizar(self, texto: str):
        return word_tokenize(texto, language="spanish")

    def eliminar_stopwords(self, tokens):
        return [t for t in tokens if quitar_acentos(t) not in self.stopwords and len(t) > 1]

    def reducir(self, tokens):
        if self.metodo == "stemming":
            return [self.stemmer.stem(t) for t in tokens]
        if self.metodo == "lematizacion" and self.nlp is not None:
            doc = self.nlp(" ".join(tokens))
            return [quitar_acentos(t.lemma_.lower()) for t in doc]
        return tokens

    def procesar(self, texto: str, detalle: bool = False):
        normalizado = self.normalizar(texto, quitar_tildes=(self.metodo != "lematizacion"))
        tokens = self.tokenizar(normalizado)
        sin_stop = self.eliminar_stopwords(tokens)
        reducidos = self.reducir(sin_stop)
        if detalle:
            return {
                "original": texto,
                "normalizado": normalizado,
                "tokens": tokens,
                "sin_stopwords": sin_stop,
                "reducidos": reducidos,
            }
        return reducidos

    def __getstate__(self):
        estado = self.__dict__.copy()
        estado["nlp"] = None
        return estado

    def __setstate__(self, estado):
        self.__dict__.update(estado)
        if self.metodo == "lematizacion":
            self._cargar_spacy()


if __name__ == "__main__":
    pre = PreprocesadorTexto()
    for frase in ["¿A qué hora ABREN la tienda el sábado?", "Quiero hablar con un asesor, por favor!!"]:
        for paso, valor in pre.procesar(frase, detalle=True).items():
            print(f"{paso:>14}: {valor}")
        print("-" * 60)