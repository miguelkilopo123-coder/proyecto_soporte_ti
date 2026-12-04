from nltk.chat.util import Chat, reflections
from modulo3_conocimiento import pares_generales


def crear_motor_chatbot():
    return Chat(pares_generales, reflections)