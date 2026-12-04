# modulo3_conocimiento.py
# Módulo 3: Base de conocimiento de reglas y expresiones regulares de respaldo

pares_generales = [
    [
        r"(.*)(hola|buenos dias|buenas tardes|buenas noches|que tal)(.*)",
        ["¡Hola! Soy el asistente virtual de atención TI. ¿En qué te puedo ayudar hoy?"]
    ],
    [
        r"(.*)(horario|abierto|abren|cierran)(.*)",
        ["Nuestro horario de atención general es de Lunes a Viernes de 9:00 AM a 6:00 PM."]
    ],
    [
        r"(.*)(servicios|catalogo|informacion|ofrecen|reparan|venden)(.*)",
        ["Ofrecemos servicios de consultoría, soporte técnico y ventas generales de equipo de cómputo."]
    ],
    [
        r"(.*)(humano|asesor|telefono|contacto|persona|queja)(.*)",
        ["Para atención personalizada y resolver temas complejos, comunícate al 52-666-666."]
    ],
    [
        r"(.*)(ubicacion|donde estan|direccion|sucursal)(.*)",
        ["Nuestras oficinas centrales se encuentran en el Centro Histórico, Edificio Principal, Piso 2."]
    ],
    [
        r"(.*)(adios|gracias|nos vemos|bye|hasta luego)(.*)",
        ["¡Gracias por contactarnos! Que tengas un excelente día."]
    ],
    [
        r"(.*)",
        ["Soy un asistente de soporte TI. Por favor reformula tu consulta sobre horarios, servicios, ubicación o escribe 'contacto' para hablar con un asesor."]
    ]
]
