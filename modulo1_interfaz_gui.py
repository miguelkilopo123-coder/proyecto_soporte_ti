# modulo1_interfaz_gui.py
# Módulo 1: Interfaz gráfica local heredada con Tkinter (mantenida por compatibilidad)

import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from tkinter import scrolledtext, filedialog
from modulo4_flujo import GestorFlujo

DESPEDIDAS = {"adios", "adiós", "gracias", "nos vemos", "bye"}


class InterfazGrafica:
    def __init__(self, root):
        self.gestor = GestorFlujo()
        self.root = root
        self.root.title("Asistente Virtual TI (Modo Local)")
        self.root.geometry("480x560")

        self.chat_area = scrolledtext.ScrolledText(root, state=tk.DISABLED, wrap=tk.WORD, bg="white")
        self.chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        frame_inferior = tk.Frame(root)
        frame_inferior.pack(padx=10, pady=10, fill=tk.X)

        self.entrada = tk.Entry(frame_inferior, font=("Arial", 12))
        self.entrada.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.entrada.bind("<Return>", self.enviar_mensaje)

        tk.Button(frame_inferior, text="Imagen", command=self.enviar_imagen,
                  bg="#5C2D91", fg="white").pack(side=tk.RIGHT, padx=(5, 0))
        tk.Button(frame_inferior, text="Enviar", command=self.enviar_mensaje,
                  bg="#0078D7", fg="white").pack(side=tk.RIGHT)

        self.mostrar_mensaje(
            "Asistente",
            "¡Hola! Soy el asistente virtual. Escribe tu consulta o envía una foto de una "
            "laptop, computadora de escritorio o impresora con el botón 'Imagen'."
        )

    def enviar_mensaje(self, event=None):
        texto_usuario = self.entrada.get().strip()
        if not texto_usuario:
            return
        self.mostrar_mensaje("Tú", texto_usuario)
        self.entrada.delete(0, tk.END)
        self.mostrar_mensaje("Asistente", self.gestor.procesar_entrada(texto_usuario))
        if texto_usuario.lower() in DESPEDIDAS:
            self.root.after(2000, self.root.destroy)

    def enviar_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp")]
        )
        if not ruta:
            return
        self.mostrar_mensaje("Tú", f"[Imagen enviada: {os.path.basename(ruta)}]")
        self.mostrar_mensaje("Asistente", self.gestor.procesar_imagen(ruta))

    def mostrar_mensaje(self, remitente, mensaje):
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"{remitente}: {mensaje}\n\n")
        self.chat_area.yview(tk.END)
        self.chat_area.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = InterfazGrafica(root)
    root.mainloop()