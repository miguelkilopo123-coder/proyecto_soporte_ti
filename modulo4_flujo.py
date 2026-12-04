# modulo4_flujo.py
# Módulo 4: Gestor de flujo conversacional local delegado al Agente Híbrido

import os
from agente_inteligente import AgenteHibridoTI


class GestorFlujo:
    def __init__(self, umbral_intencion=0.45):
        self.agente = AgenteHibridoTI(umbral_intencion=umbral_intencion)
        self.session_id = "sesion-escritorio-local"

    def procesar_entrada(self, texto_usuario: str) -> str:
        if texto_usuario.lower().startswith("imagen:"):
            ruta = texto_usuario.split(":", 1)[1].strip().strip('"')
            return self.procesar_imagen(ruta)
        salida = self.agente.percibir_y_actuar(session_id=self.session_id, texto=texto_usuario)
        return salida["respuesta"]

    def procesar_imagen(self, ruta_imagen: str) -> str:
        if not os.path.isfile(ruta_imagen):
            return f"No encontré la imagen en la ruta indicada: {ruta_imagen}"
        try:
            with open(ruta_imagen, "rb") as f:
                datos_bytes = f.read()
            salida = self.agente.percibir_y_actuar(session_id=self.session_id, imagen_bytes=datos_bytes)
            return salida["respuesta"]
        except Exception:
            return "No pude leer la imagen. Verifica que sea un archivo JPG, PNG o BMP válido."