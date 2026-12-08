"""Ventana principal del proyecto (Valery).

Junta las partes en pestañas: chat seguro, cifrado y Hamming (de Angie).
Se ejecuta con: py src/main.py
"""
import ctypes
import os
import tkinter as tk
from functools import partial
from tkinter import font, ttk

import cifrado
from estilo import (FONDO, LILA, LILA_OSCURO, ROSA, TEXTO, VERDE, ROJO, LETRA, Tarjeta,
                    aplicar_estilo, caja_texto)
from vista_chat import VistaChat
from vista_hamming import VistaHamming


class SelectorMetodo(ttk.Frame):
    # para elegir César (con un número) o Vigenère (con una palabra)
    def __init__(self, padre):
        super().__init__(padre)
        self.metodo = tk.StringVar(value="cesar")
        ttk.Radiobutton(self, text="César", value="cesar", variable=self.metodo,
                        command=self.cambiar).pack(side="left")
        ttk.Radiobutton(self, text="Vigenère", value="vigenere", variable=self.metodo,
                        command=self.cambiar).pack(side="left", padx=6)
        self.etiqueta = ttk.Label(self, text="Desplazamiento k:")
        self.etiqueta.pack(side="left", padx=(12, 4))
        self.clave = ttk.Entry(self, width=12)
        self.clave.insert(0, "3")
        self.clave.pack(side="left")

    def cambiar(self):
        self.clave.delete(0, "end")
        if self.metodo.get() == "cesar":
            self.etiqueta.config(text="Desplazamiento k:")
            self.clave.insert(0, "3")
        else:
            self.etiqueta.config(text="Clave (letras):")
            self.clave.insert(0, "CLAVE")

    def valores(self):
        return self.metodo.get(), self.clave.get().strip()


class VistaCifrado(ttk.Frame):
    def __init__(self, padre=None):
        super().__init__(padre, padding=12)
        ttk.Label(self, text="Cifrado César y Vigenère",
                  font=(LETRA, 18, "bold")).pack(anchor="w")
        ttk.Label(self, text="Cada letra se mueve en el alfabeto: "
                  "C = (P + k) mod 26").pack(anchor="w")

        self.selector = SelectorMetodo(self)
        self.selector.pack(anchor="w", pady=8)

        ttk.Label(self, text="Texto:").pack(anchor="w")
        marco, self.entrada = caja_texto(self, height=3, width=60, font=(LETRA, 12))
        marco.pack(anchor="w")

        botones = ttk.Frame(self)
        botones.pack(anchor="w", pady=8)
        ttk.Button(botones, text="Cifrar", command=self.cifrar).pack(side="left")
        ttk.Button(botones, text="Descifrar", command=self.descifrar).pack(side="left", padx=6)

        ttk.Label(self, text="Resultado:").pack(anchor="w")
        marco, self.salida = caja_texto(self, height=3, width=60, font=(LETRA, 12),
                                        state="disabled")
        marco.pack(anchor="w")
        self.mensaje = ttk.Label(self, text="")
        self.mensaje.pack(anchor="w", pady=6)

    def cifrar(self):
        self.procesar(cifrado.cifrar)

    def descifrar(self):
        self.procesar(cifrado.descifrar)

    def procesar(self, funcion):
        texto = self.entrada.get("1.0", "end-1c")
        metodo, clave = self.selector.valores()
        try:
            resultado = funcion(texto, metodo, clave)
        except ValueError:
            self.mensaje.config(text="Clave inválida: César usa un número y "
                                "Vigenère una palabra.", foreground=ROJO)
            return
        self.salida.config(state="normal")
        self.salida.delete("1.0", "end")
        self.salida.insert("1.0", resultado)
        self.salida.config(state="disabled")
        self.mensaje.config(text="Listo.", foreground=VERDE)


def centrar(ventana, ancho, alto):
    # tamaño fijo (sin pasarse de la pantalla) y en el centro
    ancho = min(ancho, ventana.winfo_screenwidth() - 40)
    alto = min(alto, ventana.winfo_screenheight() - 100)
    x = (ventana.winfo_screenwidth() - ancho) // 2
    y = max((ventana.winfo_screenheight() - alto) // 2 - 30, 0)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def dibujar_pluma(padre):
    # logo: una pluma inclinada, con su cañón y las barbas
    c = tk.Canvas(padre, width=36, height=36, bg=LILA, highlightthickness=0)
    c.create_polygon(8, 28, 8, 18, 15, 9, 24, 4, 33, 3, 32, 12, 27, 21, 18, 27,
                     smooth=True, fill=LILA_OSCURO, outline="")
    c.create_line(3, 34, 12, 25, 21, 15, 29, 7, smooth=True, fill=TEXTO, width=1.5)
    c.create_line(3, 34, 10, 27, fill=LILA_OSCURO, width=2)
    for x1, y1, x2, y2 in [(14, 22, 12, 15), (19, 17, 18, 10), (24, 12, 23, 7),
                           (14, 22, 22, 22), (19, 17, 27, 16)]:
        c.create_line(x1, y1, x2, y2, fill=LILA)
    return c


def poner_logo(padre):
    # si existe src/logo.png se usa esa imagen; si no, la pluma dibujada
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
    if not os.path.exists(ruta):
        return dibujar_pluma(padre)
    img = tk.PhotoImage(file=ruta)
    # si la imagen es grande, se achica para que mida unos 44 px de alto
    factor = max(1, -(-img.height() // 44))
    img = img.subsample(factor, factor)
    etiqueta = tk.Label(padre, image=img, bg=LILA)
    etiqueta.imagen = img  # si no se guarda, Python la borra
    return etiqueta


def barra_oscura(ventana):
    # barra de título oscura en Windows; en otros sistemas no hace nada
    try:
        ventana.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(ventana.winfo_id())
        activar = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(activar), 4)
    except (AttributeError, OSError):
        pass


def poner_cursores(raiz):
    # cursores de Among Us (carpeta src/cursores, de rw-designer.com, dominio público)
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cursores")

    def ruta(nombre):
        return "@" + os.path.join(carpeta, nombre).replace("\\", "/")

    try:
        raiz.configure(cursor=ruta("normal.cur"))
    except tk.TclError:
        # fuera de Windows no se pueden usar archivos .cur
        raiz.configure(cursor="heart")
        return
    # los widgets que se creen después toman estos cursores
    for clase in ("*TButton", "*Button", "*TRadiobutton", "*TCheckbutton"):
        raiz.option_add(clase + ".cursor", ruta("link.ani"))
    for clase in ("*Text", "*TEntry"):
        raiz.option_add(clase + ".cursor", ruta("text.ani"))


def estirar_pestanas(pestanas):
    # reparte las pestañas a lo largo de todo el ancho de la ventana
    letra = font.Font(family=LETRA, size=12, weight="bold")
    estilo = ttk.Style(pestanas)
    ultimo = [None]

    def ajustar(evento=None):
        ancho = pestanas.winfo_width()
        if ancho <= 1 or ancho == ultimo[0]:
            return
        ultimo[0] = ancho
        textos = [pestanas.tab(t, "text") for t in pestanas.tabs()]
        n = len(textos)
        # espacio que sobra, quitando el texto, el borde de la imagen (9 px por lado)
        # y el margen de cada pestaña
        libre = ancho - sum(letra.measure(t) + 2 * 9 for t in textos) - 2
        relleno = max(libre // (2 * n), 12)
        estilo.configure("TNotebook.Tab", padding=(relleno, 9))
        estilo.map("TNotebook.Tab", padding=[("selected", (relleno, 9))])

    pestanas.bind("<Configure>", ajustar, add="+")


def main():
    raiz = tk.Tk()
    raiz.title("SafeSend")
    centrar(raiz, 960, 720)
    aplicar_estilo(raiz)
    poner_cursores(raiz)
    barra_oscura(raiz)

    cabecera = tk.Frame(raiz, bg=LILA, pady=6)
    cabecera.pack(fill="x")
    marca = tk.Frame(cabecera, bg=LILA)
    marca.pack()
    poner_logo(marca).pack(side="left", padx=(0, 6))
    tk.Label(marca, text="SAFESEND", bg=LILA, fg=ROSA,
             font=(LETRA, 19, "bold")).pack(side="left")
    tk.Label(cabecera, text="Envío seguro y confiable de mensajes", bg=LILA,
             fg=TEXTO, font=(LETRA, 10)).pack()

    pestanas = ttk.Notebook(raiz)
    pestanas.pack(fill="both", expand=True, padx=12, pady=(8, 10))
    for Vista, nombre in [(partial(VistaChat, crear_selector=SelectorMetodo), "Chat"),
                          (VistaCifrado, "Cifrado"), (VistaHamming, "Hamming(7,4)")]:
        fondo = tk.Frame(pestanas, bg=FONDO)
        tarjeta = Tarjeta(fondo)
        tarjeta.pack(fill="both", expand=True)
        Vista(tarjeta.cuerpo).pack(anchor="n")
        pestanas.add(fondo, text=nombre)
    estirar_pestanas(pestanas)

    raiz.mainloop()


if __name__ == "__main__":
    main()
