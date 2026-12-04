# app_streamlit.py
# Interfaz Web Multimodal encapsulada en Streamlit para consumo de la API REST Flask

import base64
import os
import uuid
import requests
import streamlit as st

st.set_page_config(
    page_title="Soporte TI Multimodal | Agente Inteligente",
    page_icon="💻",
    layout="wide",
)

MAX_BYTES_IMAGEN = 8 * 1024 * 1024  # 8 MB

URL_DEFECTO = os.environ.get("FLASK_API_URL", "")
if not URL_DEFECTO:
    try:
        URL_DEFECTO = st.secrets.get("FLASK_API_URL", "http://127.0.0.1:5000")
    except Exception:
        URL_DEFECTO = "http://127.0.0.1:5000"

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [{
        "role": "assistant",
        "content": (
            "¡Hola! Soy el **Agente Inteligente de Soporte y Ventas TI** (asistido por IA). "
            "Escribe tu consulta o sube la fotografía de tu **laptop, PC de escritorio o impresora** "
            "en el panel izquierdo para recibir diagnóstico preliminar."
        ),
    }]
if "ultima_telemetria" not in st.session_state:
    st.session_state.ultima_telemetria = None
if "acciones_rapidas" not in st.session_state:
    st.session_state.acciones_rapidas = [
        "¿Cuál es su horario?",
        "¿Qué servicios ofrecen?",
        "¿Dónde están ubicados?",
        "Quiero hablar con un asesor",
    ]

# --- Barra Lateral: Configuración API, Carga Visual Validada y Control de Sesión ---
with st.sidebar:
    st.header("⚙️ Centro de Diagnóstico TI")
    api_url = st.text_input("URL API Flask (Local o Cloudflare Tunnel)", value=URL_DEFECTO).rstrip("/")

    salud_ok = False
    try:
        r_health = requests.get(f"{api_url}/api/v1/health", timeout=3)
        if r_health.status_code == 200:
            info_salud = r_health.json()
            salud_ok = True
            st.success(f"Conectado | Visión: {info_salud.get('modelo_visual')}")
        else:
            st.error(f"El servidor respondió con estado HTTP {r_health.status_code}")
    except requests.RequestException:
        st.warning("Servidor Flask no detectado. Verifica que `api_flask.py` o el túnel estén activos.")

    st.divider()
    st.subheader("📷 Clasificador Visual de Equipos")
    st.caption(
        "🔒 **Privacidad:** Evita mostrar datos personales o contraseñas en pantalla. "
        "Las fotos se analizan en memoria RAM y nunca se guardan en disco."
    )
    archivo_img = st.file_uploader("Selecciona imagen (JPG/PNG, máx. 8 MB)", type=["jpg", "jpeg", "png"])
    comentario_img = st.text_input("Consulta adicional sobre el equipo (opcional)", placeholder="Ej. ¿Qué mantenimiento requiere?")

    if archivo_img is not None:
        archivo_valido = True
        if archivo_img.size == 0:
            st.error("⚠️ El archivo seleccionado está vacío (0 bytes). Elige una imagen válida.")
            archivo_valido = False
        elif archivo_img.size > MAX_BYTES_IMAGEN:
            st.error("⚠️ La imagen supera el límite de 8 MB. Reduce su tamaño e intenta de nuevo.")
            archivo_valido = False
        else:
            st.image(archivo_img, caption="Vista previa cargada", use_container_width=True)

        if st.button(
            "🔍 Analizar Equipo con IA",
            type="primary",
            use_container_width=True,
            disabled=(not salud_ok or not archivo_valido),
        ):
            with st.spinner("Ejecutando visión artificial y deliberación del agente..."):
                try:
                    img_bytes = archivo_img.getvalue()
                    payload = {
                        "session_id": st.session_state.session_id,
                        "texto": comentario_img,
                        "imagen_base64": base64.b64encode(img_bytes).decode("utf-8"),
                    }
                    resp = requests.post(f"{api_url}/api/v1/interactuar", json=payload, timeout=30)
                    datos = resp.json()
                    if resp.status_code == 200:
                        etiqueta = f"📷 *[Imagen enviada: {archivo_img.name}]*" + (f" — {comentario_img}" if comentario_img else "")
                        st.session_state.mensajes.append({"role": "user", "content": etiqueta})
                        st.session_state.mensajes.append({"role": "assistant", "content": datos["respuesta"]})
                        st.session_state.ultima_telemetria = datos
                        st.session_state.acciones_rapidas = datos.get("acciones_sugeridas", [])
                        st.rerun()
                    else:
                        st.error(f"No se pudo procesar la imagen: {datos.get('error', 'Error desconocido')}")
                except requests.Timeout:
                    st.error("⏳ La inferencia tardó demasiado (Timeout). Verifica tu conexión e intenta nuevamente.")
                except requests.RequestException as e:
                    st.error(f"⚠️ Error de comunicación con la API Flask: {e}")

    st.divider()
    if st.button("🗑️ Reiniciar Conversación", use_container_width=True):
        try:
            requests.post(
                f"{api_url}/api/v1/sesion/reiniciar",
                json={"session_id": st.session_state.session_id},
                timeout=3,
            )
        except requests.RequestException:
            pass
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.mensajes = st.session_state.mensajes[:1]
        st.session_state.ultima_telemetria = None
        st.rerun()

# --- Área Principal: Chat + Inspector del Agente ---
col_chat, col_panel = st.columns([2.1, 1.1])


def enviar_consulta_texto(texto_envio: str):
    texto_limpio = texto_envio.strip()
    if not texto_limpio:
        st.warning("Escribe un mensaje antes de enviar.")
        return
    st.session_state.mensajes.append({"role": "user", "content": texto_limpio})
    try:
        resp = requests.post(
            f"{api_url}/api/v1/interactuar",
            json={"session_id": st.session_state.session_id, "texto": texto_limpio},
            timeout=15,
        )
        datos = resp.json()
        if resp.status_code == 200:
            st.session_state.mensajes.append({"role": "assistant", "content": datos["respuesta"]})
            st.session_state.ultima_telemetria = datos
            st.session_state.acciones_rapidas = datos.get("acciones_sugeridas", [])
        else:
            st.session_state.mensajes.append({
                "role": "assistant",
                "content": f"⚠️ No se pudo completar la consulta: {datos.get('error', 'Error en solicitud.')}",
            })
    except requests.Timeout:
        st.session_state.mensajes.append({
            "role": "assistant",
            "content": "⏳ El servidor tardó demasiado en responder. Por favor intenta de nuevo o llama al **52-666-666**.",
        })
    except requests.RequestException:
        st.session_state.mensajes.append({
            "role": "assistant",
            "content": "⚠️ Sin conexión con la API de inferencia Flask. Verifica el servidor o comunícate al **52-666-666**.",
        })


with col_chat:
    st.title("💻 Mesa de Ayuda Inteligente TI")
    contenedor_mensajes = st.container(height=470)
    with contenedor_mensajes:
        for m in st.session_state.mensajes:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

    if st.session_state.acciones_rapidas:
        cols_btn = st.columns(len(st.session_state.acciones_rapidas))
        for idx, accion in enumerate(st.session_state.acciones_rapidas):
            if cols_btn[idx].button(accion, key=f"qar_{idx}", use_container_width=True):
                enviar_consulta_texto(accion)
                st.rerun()

    entrada_chat = st.chat_input("Pregunta por horarios, servicios, ubicación o dudas sobre tu equipo...")
    if entrada_chat:
        enviar_consulta_texto(entrada_chat)
        st.rerun()

with col_panel:
    st.subheader("🧠 Coordinación del Agente IA")
    tel = st.session_state.ultima_telemetria
    if tel:
        c1, c2 = st.columns(2)
        c1.metric("Equipo en Memoria", (tel.get("equipo_en_memoria") or "Ninguno").capitalize())
        c2.metric("Latencia API", f"{tel.get('latencia_ms', 0)} ms")
        st.markdown(f"**Política ejecutada:** `{tel.get('modo_agente')}`")

        if tel.get("intencion"):
            conf_t = min(max(float(tel.get("confianza_texto", 0.0)), 0.0), 1.0)
            st.progress(conf_t, text=f"Intención NLP: {tel['intencion']} ({conf_t:.0%})")

        vis = tel.get("resultado_visual")
        if vis:
            st.markdown("**Probabilidades Clasificador Visual (Top-3):**")
            for clase_v, prob_v in vis.get("top", []):
                p_clamp = min(max(float(prob_v), 0.0), 1.0)
                st.progress(p_clamp, text=f"{clase_v}: {p_clamp:.1%}")

        if tel.get("traza_coordinacion"):
            with st.expander("🔗 Evidencia de Intercambio (NLP ↔ Visión ↔ Agente)", expanded=True):
                for etapa in tel["traza_coordinacion"]:
                    st.caption(f"**Paso {etapa['paso']}:** `{etapa['origen']}` ➔ `{etapa['destino']}`")
                    st.json(etapa["mensaje"])
    else:
        st.info("Interactúa en el chat o sube una fotografía para observar en vivo el intercambio de datos entre los 3 componentes de IA.")

    with st.expander("📊 Monitoreo del Servidor (/api/v1/metrics)"):
        if st.button("Consultar telemetría acumulada", disabled=not salud_ok):
            try:
                st.json(requests.get(f"{api_url}/api/v1/metrics", timeout=4).json())
            except requests.RequestException:
                st.warning("No se pudo recuperar /api/v1/metrics.")