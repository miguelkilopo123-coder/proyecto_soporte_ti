# agente_inteligente.py
# Agente Inteligente Híbrido (Reactivo + Deliberativo) con traza explícita de intercambio IA

import os
import random
import time
from modulo2_procesamiento import crear_motor_chatbot
from modulo6_datos_intenciones import RESPUESTAS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PLANES_SERVICIO_POR_EQUIPO = {
    "laptop": (
        "Dado que tu equipo es una **laptop**, nuestro servicio especializado cubre reemplazo de "
        "pantalla/batería, reparación de bisagras, limpieza con pasta térmica y mejora a SSD. "
        "Te sugerimos traerla con su cargador original."
    ),
    "escritorio": (
        "Para tu **computadora de escritorio**, realizamos diagnóstico de fuente de poder, tarjeta "
        "madre, ampliación de RAM/GPU y mantenimiento preventivo. Solo necesitas traer el gabinete (CPU)."
    ),
    "impresora": (
        "Al tratarse de una **impresora**, atendemos atascos de papel, limpieza ultrasónica de cabezales, "
        "reseteo de almohadillas y configuración Wi-Fi. Trae una hoja de prueba si aún logra imprimir."
    ),
}


class AgenteHibridoTI:
    def __init__(self, umbral_intencion=0.45):
        self.umbral_intencion = umbral_intencion
        self.motor_reglas = crear_motor_chatbot()
        self.clasificador_texto = self._cargar_nlp()
        self.clasificador_imagen = self._cargar_vision()
        self.sesiones = {}

    def _cargar_nlp(self):
        try:
            from modulo7_clasificador_intenciones import ClasificadorIntenciones
            ruta = os.path.join(BASE_DIR, "modelos", "clasificador_intenciones.joblib")
            return ClasificadorIntenciones(ruta=ruta)
        except Exception as e:
            print(f"[Agente] Clasificador NLP no encontrado ({e}). Se usará motor de reglas.")
            return None

    def _cargar_vision(self):
        try:
            from modulo11_clasificador_imagen import ClasificadorImagen
            return ClasificadorImagen()
        except Exception as e:
            print(f"[Agente] Modelo CNN propio no hallado ({e}). Activando MobileNetV2 ImageNet.")
        try:
            from modulo12_clasificador_imagenet import ClasificadorImageNet
            return ClasificadorImageNet()
        except Exception as e:
            print(f"[Agente] Sin clasificador visual disponible ({e}).")
            return None

    def obtener_estado(self, session_id: str) -> dict:
        if session_id not in self.sesiones:
            self.sesiones[session_id] = {
                "equipo_detectado": None,
                "ultimo_resultado_visual": None,
                "historial_intenciones": [],
                "fallos_consecutivos": 0,
                "ultima_actividad": time.time(),
            }
        self.sesiones[session_id]["ultima_actividad"] = time.time()
        return self.sesiones[session_id]

    def reiniciar_sesion(self, session_id: str):
        self.sesiones.pop(session_id, None)

    def percibir_y_actuar(self, session_id: str, texto: str = "", imagen_bytes: bytes = None) -> dict:
        estado = self.obtener_estado(session_id)
        percepcion_visual = None
        intencion, conf_texto = None, 0.0

        # 1. Percepción Visual
        if imagen_bytes is not None:
            if not self.clasificador_imagen:
                return self._formatear_salida(
                    "El módulo de visión no está activo actualmente. Escribe 'contacto' para asistencia.",
                    estado, modo="error_sensor", acciones=["Contactar asesor", "Ver servicios"]
                )
            percepcion_visual = self.clasificador_imagen.predecir(imagen_bytes)
            estado["ultimo_resultado_visual"] = percepcion_visual
            if percepcion_visual["confiable"] and percepcion_visual["es_equipo"]:
                estado["equipo_detectado"] = percepcion_visual["clase"]

        # 2. Percepción Lingüística
        texto_limpio = (texto or "").strip()
        if texto_limpio and self.clasificador_texto:
            intencion, conf_texto = self.clasificador_texto.predecir(texto_limpio)
            if conf_texto >= self.umbral_intencion:
                estado["historial_intenciones"].append(intencion)
                estado["fallos_consecutivos"] = 0
            else:
                intencion = "baja_confianza"
                estado["fallos_consecutivos"] += 1
        elif texto_limpio:
            intencion = "regla_simbolica"

        # 3. Capa Reactiva: Escalamiento inmediato o por 3 fallos seguidos
        if intencion == "contacto" or estado["fallos_consecutivos"] >= 3:
            motivo = "escalamiento_frustracion" if estado["fallos_consecutivos"] >= 3 else "reactivo_contacto"
            estado["fallos_consecutivos"] = 0
            equipo_ctx = f" (registré en tu sesión el equipo: **{estado['equipo_detectado']}**)" if estado["equipo_detectado"] else ""
            resp = (
                f"Te canalizo de inmediato con un especialista humano{equipo_ctx}. "
                "Comunícate al **52-666-666** (Lunes a Viernes, 9:00 AM a 6:00 PM) para atención prioritaria."
            )
            return self._formatear_salida(
                resp, estado, modo=motivo, intencion=intencion, conf_texto=conf_texto,
                visual=percepcion_visual, acciones=["¿Cuál es su horario?", "¿Dónde están ubicados?"]
            )

        # 4. Capa Deliberativa Multimodal
        if percepcion_visual and not texto_limpio:
            return self._deliberar_solo_imagen(percepcion_visual, estado)

        if percepcion_visual and texto_limpio:
            base_visual = self._deliberar_solo_imagen(percepcion_visual, estado)["respuesta"]
            complemento = self._deliberar_texto_contextual(intencion, texto_limpio, estado)
            return self._formatear_salida(
                f"{base_visual}\n\n**Sobre tu pregunta:** {complemento}",
                estado, modo="deliberativo_multimodal", intencion=intencion,
                conf_texto=conf_texto, visual=percepcion_visual,
                acciones=["¿Qué servicios incluye?", "¿Cuál es su horario?", "¿Dónde están ubicados?"]
            )

        respuesta_texto = self._deliberar_texto_contextual(intencion, texto_limpio, estado)
        modo = "reactivo_rapido" if intencion in ("saludo", "despedida") else "deliberativo_contextual"
        acciones = self._sugerir_acciones(intencion, estado)
        return self._formatear_salida(
            respuesta_texto, estado, modo=modo, intencion=intencion,
            conf_texto=conf_texto, visual=estado["ultimo_resultado_visual"], acciones=acciones
        )

    def _deliberar_solo_imagen(self, r: dict, estado: dict) -> dict:
        ci = self.clasificador_imagen
        if r["confiable"] and not r["es_equipo"]:
            msg = (
                f"Analicé la fotografía pero no corresponde a un equipo de cómputo soportado. "
                f"{ci.sugerencia('otro')} ¿Deseas subir otra toma donde se aprecie el equipo completo?"
            )
            acciones = ["¿Qué servicios ofrecen?", "Quiero hablar con un asesor"]
        elif r["confiable"]:
            msg = (
                f"Identifiqué **{ci.nombre(r['clase'])}** con **{r['confianza']:.0%}** de confianza. "
                f"{PLANES_SERVICIO_POR_EQUIPO[r['clase']]} ¿Quieres revisar horarios para traerlo o nuestra dirección?"
            )
            acciones = ["¿Cuál es su horario?", "¿Dónde están ubicados?", "Quiero hablar con un asesor"]
        else:
            opciones = " o ".join(f"{ci.corto(c)} ({p:.0%})" for c, p in r["top"][:2])
            msg = (
                f"No tengo certeza suficiente sobre la imagen (podría ser {opciones}). "
                "Te sugiero enviar una foto frontal con buena iluminación o contactar a un asesor."
            )
            acciones = ["Quiero hablar con un asesor", "¿Qué servicios ofrecen?"]
        return self._formatear_salida(msg, estado, modo="deliberativo_visual", visual=r, acciones=acciones)

    def _deliberar_texto_contextual(self, intencion: str, texto_original: str, estado: dict) -> str:
        equipo = estado["equipo_detectado"]
        if intencion == "consulta_imagen":
            ult = estado["ultimo_resultado_visual"]
            if not ult:
                return "Aún no has subido ninguna foto en esta sesión. Usa el cargador de imágenes en la barra lateral."
            detalle = ", ".join(f"{self.clasificador_imagen.corto(c)}: {p:.0%}" for c, p in ult["top"])
            return (
                f"En la última evaluación visual detecté **{self.clasificador_imagen.corto(ult['clase'])}** "
                f"(confianza: {ult['confianza']:.0%}; Top-3: {detalle})."
            )
        if intencion == "servicios" and equipo:
            return PLANES_SERVICIO_POR_EQUIPO[equipo]
        if intencion == "ubicacion" and equipo:
            return (
                f"Puedes traer tu **{self.clasificador_imagen.corto(equipo).lower()}** a nuestra sucursal en "
                "Centro Histórico, Edificio Principal, Piso 2 (área de recepción técnica)."
            )
        if intencion in RESPUESTAS:
            return random.choice(RESPUESTAS[intencion])
        return self.motor_reglas.respond(texto_original)

    @staticmethod
    def _sugerir_acciones(intencion: str, estado: dict) -> list:
        if estado["equipo_detectado"]:
            return ["¿Qué servicios ofrecen?", "¿A qué hora abren?", "¿Dónde llevo mi equipo?"]
        if intencion == "horario":
            return ["¿Dónde están ubicados?", "¿Qué servicios ofrecen?", "Quiero hablar con un asesor"]
        return ["¿Cuál es su horario?", "¿Qué servicios ofrecen?", "¿Dónde están ubicados?", "Ayuda"]

    @staticmethod
    def _formatear_salida(respuesta, estado, modo, intencion=None, conf_texto=0.0, visual=None, acciones=None):
        traza_coordinacion = [
            {
                "paso": 1,
                "origen": "Chatbot NLP (Módulos 2, 5, 7)",
                "destino": "Agente Inteligente Híbrido",
                "mensaje": {
                    "intencion_detectada": intencion or "sin_texto",
                    "confianza_nlp": round(float(conf_texto), 4),
                    "umbral_aplicado": 0.45,
                },
            },
            {
                "paso": 2,
                "origen": "Clasificador Visual CNN (Módulos 9, 11, 12)",
                "destino": "Agente Inteligente Híbrido",
                "mensaje": {
                    "inferencia_visual": visual["clase"] if visual else None,
                    "confianza_visual": round(float(visual["confianza"]), 4) if visual else None,
                    "es_equipo_valido": visual["es_equipo"] if visual else None,
                },
            },
            {
                "paso": 3,
                "origen": "Agente Inteligente Híbrido",
                "destino": "Interfaz Web Streamlit",
                "mensaje": {
                    "creencia_equipo_sesion": estado["equipo_detectado"],
                    "fallos_consecutivos": estado["fallos_consecutivos"],
                    "politica_ejecutada": modo,
                    "acciones_ui_generadas": acciones or [],
                },
            },
        ]
        return {
            "respuesta": respuesta,
            "modo_agente": modo,
            "intencion": intencion,
            "confianza_texto": round(float(conf_texto), 4),
            "equipo_en_memoria": estado["equipo_detectado"],
            "resultado_visual": visual,
            "fallos_consecutivos": estado["fallos_consecutivos"],
            "acciones_sugeridas": acciones or [],
            "traza_coordinacion": traza_coordinacion,
        }