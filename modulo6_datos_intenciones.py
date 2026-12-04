# modulo6_datos_intenciones.py
# Módulo 6: Dataset etiquetado de intenciones y banco de respuestas

DATOS_INTENCIONES = {
    "saludo": [
        "hola", "buenos días", "buenas tardes", "buenas noches", "qué tal",
        "hola, ¿cómo estás?", "hey, buen día", "saludos", "hola asistente",
        "buen día, necesito ayuda", "buenas", "hola, ¿hay alguien ahí?",
        "muy buenos días", "hola, qué onda", "holi", "qué onda",
        "hola, buenas tardes", "buen día", "hola, qué tal todo", "¿cómo te va?",
        "holaa", "ola", "hola bot", "hola, buenas noches", "muy buenas tardes",
        "saludos cordiales", "hola, ¿me puedes atender?", "hey", "hello", "hi",
        "buenas, ¿qué tal?", "hola de nuevo", "otra vez yo, hola", "hola, ¿qué tal tu día?",
        "buenos días, asistente", "qué hay", "hola, ¿estás disponible?",
        "buenas tardes, ¿cómo están?", "hola, mucho gusto", "saludos, asistente virtual",
    ],
    "horario": [
        "¿cuál es su horario?", "¿a qué hora abren?", "¿a qué hora cierran?",
        "¿están abiertos el sábado?", "¿abren los domingos?", "horario de atención",
        "¿hasta qué hora atienden?", "¿qué días trabajan?", "¿están abiertos ahorita?",
        "¿a qué hora puedo ir?", "¿abren en días festivos?",
        "quiero saber el horario de la tienda", "¿a partir de qué hora atienden?",
        "¿cierran a mediodía?", "¿abren hoy?", "¿cuál es el horario de soporte técnico?",
        "¿trabajan los fines de semana?", "¿a qué hora termina la atención?",
        "¿qué horario tienen entre semana?", "¿atienden en la tarde?",
        "¿abren el lunes?", "¿cuál es el horario de la oficina?", "¿a qué hora abren mañana?",
        "¿atienden los sábados?", "¿cierran los domingos?", "¿hasta qué hora hay atención?",
        "¿qué horario manejan?", "¿están abiertos en este momento?",
        "¿a qué hora empiezan a atender?", "¿abren temprano?", "¿hasta qué hora está abierto?",
        "¿tienen horario corrido?", "¿abren el viernes?", "orario de atencion",
        "¿cuándo abren?", "¿qué días abren?", "¿a qué hora cierra la oficina?",
        "¿puedo ir en la tarde?", "¿a qué hora atienden?", "horarios",
    ],
    "servicios": [
        "¿qué servicios ofrecen?", "¿qué venden?", "quiero ver el catálogo",
        "¿dan soporte técnico?", "información de sus servicios", "¿hacen consultoría?",
        "¿qué productos tienen?", "¿reparan equipos?", "me interesa comprar un producto",
        "¿qué tipo de soporte dan?", "necesito información sobre lo que ofrecen",
        "¿tienen garantía los productos?", "¿cuáles son sus precios?",
        "¿venden electrodomésticos?", "¿reparan laptops?", "¿venden impresoras?",
        "¿dan mantenimiento a computadoras de escritorio?", "¿instalan impresoras?",
        "¿tienen computadoras en venta?", "¿qué ofrecen para empresas?",
        "¿hacen instalación de equipos?", "¿configuran computadoras?",
        "¿qué hacen?", "¿a qué se dedican?", "¿ofrecen asesoría?", "¿venden laptops?",
        "¿tienen impresoras a la venta?", "¿reparan impresoras?", "¿formatean computadoras?",
        "¿instalan programas?", "¿hacen diagnósticos de equipos?", "¿dan servicio a domicilio?",
        "¿qué tipo de consultoría ofrecen?", "¿cuánto cuesta una reparación?",
        "¿tienen ofertas?", "¿venden accesorios de cómputo?", "¿hacen mantenimiento preventivo?",
        "¿actualizan equipos?", "¿qué marcas manejan?", "¿cambian pantallas de laptop?",
        "¿quitan virus?", "mi computadora está lenta, ¿la pueden revisar?",
        "quiero conocer sus productos", "servicios",
    ],
    "contacto": [
        "quiero hablar con un humano", "comunícame con un asesor", "¿cuál es su teléfono?",
        "necesito hablar con una persona", "dame un número de contacto",
        "¿tienen correo electrónico?", "quiero levantar una queja",
        "esto no me sirve, pásame con alguien", "¿cómo los contacto?",
        "necesito atención personalizada", "llamar a un operador", "¿tienen whatsapp?",
        "contacto", "quiero hablar con un agente", "necesito que me llamen",
        "¿a qué número puedo llamar?", "quiero hablar con soporte por teléfono",
        "¿tienen línea de atención?", "pásame con un operador",
        "no entiendo, quiero un asesor", "quiero reportar un problema con mi compra",
        "¿me pasas el teléfono?", "número de atención a clientes",
        "quiero hablar con alguien de soporte", "necesito un asesor de ventas",
        "¿cómo me comunico con ustedes?", "quiero poner una queja",
        "tengo un problema y necesito hablar con alguien", "¿hay un número de soporte?",
        "dame el teléfono de la oficina", "¿puedo hablar con un encargado?",
        "quiero hablar con el gerente", "necesito comunicarme con un ejecutivo",
        "atención a clientes", "¿a quién le llamo?", "quiero que un asesor me contacte",
        "comunícame con soporte técnico", "¿tienen call center?",
        "necesito ayuda de una persona real", "no quiero hablar con un bot",
        "teléfono", "llámenme por favor",
    ],
    "ubicacion": [
        "¿dónde están?", "¿cuál es su dirección?", "¿dónde se encuentran sus oficinas?",
        "¿cómo llego a la tienda?", "ubicación de la sucursal",
        "¿tienen sucursal cerca de mí?", "¿en qué calle están?", "mándame la ubicación",
        "¿dónde queda la oficina central?", "¿en qué piso están?", "¿están en el centro?",
        "dirección de la oficina", "¿dónde los puedo visitar?", "¿dónde se ubican?",
        "¿dónde está la oficina?", "¿cuál es la dirección exacta?",
        "¿cómo llego a sus oficinas?", "quiero ir en persona, ¿dónde es?",
        "¿en qué edificio están?", "¿tienen oficina física?",
        "¿dónde quedan?", "¿dónde está la tienda?", "pásame la dirección",
        "¿en qué parte de la ciudad están?", "¿cómo llego a su edificio?", "ubicación",
        "dirección", "¿dónde es la oficina principal?", "¿están en el centro histórico?",
        "¿en qué zona se encuentran?", "¿cuál es el domicilio?", "¿dónde los encuentro?",
        "¿qué piso es?", "¿dónde puedo llevar mi equipo?", "¿a dónde llevo mi laptop?",
        "¿dónde están ubicados?", "quiero visitarlos, ¿dónde están?",
        "¿dónde hay una sucursal?", "¿me das la ubicación de la oficina?",
        "¿dónde está su edificio principal?",
    ],
    "despedida": [
        "adiós", "gracias", "muchas gracias", "nos vemos", "bye", "hasta luego",
        "eso es todo, gracias", "ya no necesito nada", "chao", "me retiro",
        "gracias por la ayuda", "hasta pronto", "listo, gracias", "que tengas buen día",
        "hasta mañana", "adiós, gracias", "perfecto, gracias", "eso era todo",
        "ok, gracias", "nos vemos luego",
        "adios", "bye bye", "gracias, adiós", "te agradezco", "mil gracias",
        "hasta la próxima", "eso es todo", "ya me voy", "nos hablamos", "cuídate",
        "gracias, muy amable", "excelente, gracias", "ya quedó, gracias",
        "me sirvió mucho, gracias", "listo", "terminamos", "salir",
        "gracias, eso era lo que necesitaba", "hasta luego, gracias", "buenas noches, gracias",
    ],
    "consulta_imagen": [
        "quiero mandar una foto de mi equipo", "¿puedes analizar una imagen?",
        "¿qué equipo aparece en la foto?", "¿es una laptop o una computadora de escritorio?",
        "identifica esta impresora", "te mando la foto de mi computadora",
        "¿puedes reconocer mi equipo de cómputo?", "¿qué tipo de computadora es esta?",
        "¿la imagen es de una laptop?", "analiza la foto que te envié",
        "¿qué tan seguro estás del resultado?", "¿cuál fue el resultado de la imagen?",
        "¿qué detectaste en la foto?", "¿esto es una impresora?",
        "¿puedo enviarte una imagen?", "¿cómo te mando una foto?",
        "reconoce el equipo de la imagen", "¿qué ves en la imagen?",
        "¿estás seguro de que es una laptop?", "¿lees imágenes?",
        "voy a subir una foto", "¿puedes ver imágenes?", "¿qué es esto en la foto?",
        "¿es una computadora de escritorio?", "identifica mi laptop",
        "¿me dices qué equipo es?", "¿puedes clasificar una foto?",
        "tengo una foto de mi impresora", "¿cuál es la probabilidad?",
        "¿qué porcentaje de confianza tiene?", "¿qué resultado dio la foto?",
        "dime qué hay en la imagen", "¿reconociste el equipo?", "subí una foto",
        "¿la foto es de una impresora?", "¿qué tipo de equipo detectaste?",
        "analiza esta imagen", "¿puedes identificar equipos por foto?",
        "¿aceptas fotos?", "¿qué tan confiable es el resultado?",
    ],
    "ayuda": [
        "¿qué puedes hacer?", "ayuda", "¿cómo funcionas?", "¿para qué sirves?",
        "menú", "opciones", "no sé qué preguntar", "¿qué te puedo preguntar?",
        "¿en qué me puedes ayudar?", "¿qué sabes hacer?", "muéstrame las opciones",
        "¿cómo te uso?", "¿qué temas manejas?", "instrucciones",
        "¿qué preguntas puedo hacer?", "¿cuáles son tus funciones?",
        "¿qué hago?", "no sé cómo usarte", "explícame cómo funcionas",
        "¿qué opciones tengo?", "¿qué información tienes?", "dame una lista de opciones",
        "¿cómo te pregunto algo?", "¿qué puedo hacer aquí?", "necesito orientación",
        "¿qué tipo de cosas respondes?", "¿qué cosas sabes?", "tutorial", "guía",
        "¿qué comandos hay?", "¿para qué estás?", "¿me explicas qué haces?",
    ],
}

RESPUESTAS = {
    "saludo": [
        "¡Hola! Soy el asistente virtual de atención TI. ¿En qué te puedo ayudar hoy? "
        "También puedo identificar si una foto muestra una laptop, una computadora de escritorio o una impresora.",
        "¡Bienvenido! Puedo darte información sobre horarios, servicios, ubicación y contacto, "
        "o diagnosticar un equipo de cómputo a partir de una foto. ¿Qué necesitas?",
        "¡Hola! Estoy aquí para ayudarte. Pregúntame por nuestro horario, servicios, ubicación o contacto, "
        "o carga la fotografía de tu equipo en el panel lateral.",
    ],
    "horario": [
        "Nuestro horario de atención general es de Lunes a Viernes de 9:00 AM a 6:00 PM.",
        "Te atendemos de lunes a viernes, de 9:00 AM a 6:00 PM en horario corrido.",
        "Estamos disponibles de lunes a viernes de 9:00 AM a 6:00 PM. ¿Te ayudo con nuestra ubicación o servicios?",
    ],
    "servicios": [
        "Ofrecemos servicios de consultoría, soporte técnico especializado y ventas de cómputo. "
        "Si subes una foto de tu equipo, te indicaré el plan de mantenimiento específico.",
        "Contamos con tres líneas: consultoría TI, reparación/mantenimiento de hardware y venta de equipos y consumibles.",
        "Brindamos soporte técnico para laptops, PCs de escritorio e impresoras, además de consultoría y ventas.",
    ],
    "contacto": [
        "Para atención personalizada, comunícate al **52-666-666** (Lunes a Viernes, 9:00 AM a 6:00 PM).",
        "Con gusto te canalizamos con un asesor humano en la línea directa **52-666-666**.",
    ],
    "ubicacion": [
        "Nuestras oficinas centrales se encuentran en el **Centro Histórico, Edificio Principal, Piso 2**.",
        "Puedes visitarnos en Centro Histórico, Edificio Principal, segundo piso, de lunes a viernes de 9:00 AM a 6:00 PM.",
    ],
    "despedida": [
        "¡Gracias por contactarnos! Que tengas un excelente día.",
        "¡Fue un gusto ayudarte! Aquí estaré si necesitas revisar otro equipo o consulta.",
    ],
    "ayuda": [
        "Puedo ayudarte con: **1) Horarios**, **2) Servicios**, **3) Ubicación**, **4) Contacto con un asesor** y "
        "**5) Reconocimiento visual** de laptops, computadoras de escritorio e impresoras subiendo una foto.",
        "Escribe tu duda con tus propias palabras o sube la imagen de tu equipo en la barra lateral para recibir orientación técnica.",
    ],
}


def obtener_datos():
    textos, etiquetas = [], []
    for intencion, ejemplos in DATOS_INTENCIONES.items():
        textos.extend(ejemplos)
        etiquetas.extend([intencion] * len(ejemplos))
    return textos, etiquetas