"""Estilo de la app: colores, esquinas redondeadas y letra.

Se usa en main.py y también se puede usar en cualquier vista que se corra sola:
    import estilo
    estilo.aplicar_estilo(raiz)
"""
import tkinter as tk
from tkinter import font, ttk

# colores (tema oscuro: gris carbón con turquesa y rosa)
# paleta: #373b3e  #bec8d1  #86cecb  #137a7f  #e12885
# (los nombres LILA/MORADO quedaron del tema anterior)
FONDO = "#2a2d30"        # fondo de la ventana
BLANCO = "#373b3e"       # fondo de las tarjetas
CAMPO = "#44494d"        # campos de texto y bloques
BORDE = "#585f64"
LILA = "#232629"         # cabecera
LILA_OSCURO = "#86cecb"  # turquesa claro para títulos y enlaces
MORADO = "#137a7f"       # turquesa: botones y pestaña activa
ROSA = "#e12885"         # rosa: tus burbujas del chat, foco y selección
TEXTO = "#f4f7f9"
GRIS = "#bec8d1"         # texto secundario
VERDE = "#6fdc8c"
ROJO = "#ff7b7b"
LETRA = "Bahnschrift"


def mezclar(c1, c2, t):
    # mezcla dos colores hex, t entre 0 y 1
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def imagen_redondeada(ancho, alto, radio, relleno, fondo, borde=None, grosor=0,
                      solo_arriba=False, recta_arriba_izq=False):
    """Dibuja un rectángulo con esquinas redondeadas.

    Tkinter no tiene esquinas redondeadas, así que se usa esta imagen como
    fondo de los botones, campos y pestañas. ttk estira la imagen repitiendo
    (en mosaico) su parte central, así que conviene que la imagen sea grande:
    si es chiquita, Windows tiene que dibujar miles de pedacitos en cada
    repintado y la app se pone lenta.
    """
    def color_en(x, y):
        # distancia a la esquina más cercana (si estamos en una esquina)
        cx = radio if x < radio else ancho - 1 - radio if x > ancho - 1 - radio else x
        cy = radio if y < radio else alto - 1 - radio if y > alto - 1 - radio else y
        if solo_arriba and y > radio:
            cy = y
        if recta_arriba_izq and x < radio and y < radio:
            cx, cy = x, y
        d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
        dentro = min(max(radio + 0.5 - d, 0), 1)  # suaviza el borde
        color = relleno
        if borde and d > radio - grosor:
            color = borde
        if borde and (x < grosor or x >= ancho - grosor or y < grosor or
                      (y >= alto - grosor and not solo_arriba)):
            color = borde
        return mezclar(fondo, color, dentro)

    def fila(y):
        return "{" + " ".join(color_en(x, y) for x in range(ancho)) + "}"

    img = tk.PhotoImage(width=ancho, height=alto)
    margen = max(radio, grosor) + 1
    # las filas de arriba y de abajo (esquinas) se calculan una por una
    for y in list(range(margen)) + list(range(alto - margen, alto)):
        img.put(fila(y), to=(0, y))
    # las filas del medio son todas iguales: se calcula una y se repite
    img.put(fila(margen), to=(0, margen, ancho, alto - margen))
    return img


def aplicar_estilo(raiz):
    raiz.configure(bg=FONDO)
    # letra un poco más grande en toda la app (campos de texto incluidos)
    for nombre in ("TkDefaultFont", "TkTextFont"):
        font.nametofont(nombre).configure(family=LETRA, size=11)
    img = {
        "boton": imagen_redondeada(160, 48, 9, MORADO, BLANCO),
        "boton2": imagen_redondeada(160, 48, 9, "#1a959b", BLANCO),
        "boton3": imagen_redondeada(160, 48, 9, "#4c5256", BLANCO),
        "campo": imagen_redondeada(400, 120, 8, CAMPO, BLANCO, BORDE, 2),
        "campo2": imagen_redondeada(400, 120, 8, CAMPO, BLANCO, ROSA, 2),
        "bloque": imagen_redondeada(300, 200, 9, BLANCO, BLANCO, BORDE, 2),
        "pestana": imagen_redondeada(160, 48, 9, CAMPO, FONDO, solo_arriba=True),
        "pestana2": imagen_redondeada(160, 48, 9, MORADO, FONDO, solo_arriba=True),
        "tarjeta": imagen_redondeada(600, 400, 14, BLANCO, FONDO, BORDE, 2,
                                     recta_arriba_izq=True),
    }
    raiz.imagenes = img  # si no se guardan, Python las borra

    st = ttk.Style(raiz)
    st.theme_use("clam")
    st.configure(".", background=BLANCO, foreground=TEXTO, font=(LETRA, 11))
    st.configure("TFrame", background=BLANCO)
    st.configure("TLabel", background=BLANCO, foreground=TEXTO)
    st.configure("TRadiobutton", background=BLANCO, foreground=TEXTO)
    st.map("TRadiobutton", background=[("active", BLANCO)],
           indicatorcolor=[("selected", ROSA), ("!selected", CAMPO)])

    st.configure("TCheckbutton", background=BLANCO, foreground=TEXTO)
    st.map("TCheckbutton", background=[("active", BLANCO)],
           indicatorcolor=[("selected", ROSA), ("!selected", CAMPO)])
    st.configure("Horizontal.TScale", background=ROSA, troughcolor=CAMPO,
                 bordercolor=BLANCO, lightcolor=ROSA, darkcolor=ROSA)

    for control in ("TCheckbutton", "TRadiobutton"):
        st.configure(control, indicatorbackground=CAMPO, indicatorforeground=TEXTO,
                     upperbordercolor=BORDE, lowerbordercolor=BORDE)
        st.map(control, indicatorbackground=[("selected", ROSA), ("!selected", CAMPO)])

    # botones
    st.element_create("boton", "image", img["boton"], ("disabled", img["boton3"]),
                      ("active", img["boton2"]), border=9, sticky="nsew", width=24, height=24)
    st.layout("TButton", [("boton", {"sticky": "nsew", "children": [
        ("Button.padding", {"sticky": "nsew", "children": [
            ("Button.label", {"sticky": "nsew"})]})]})])
    st.configure("TButton", foreground="white", padding=(18, 5),
                 font=(LETRA, 11, "bold"), anchor="center")
    st.map("TButton", foreground=[("disabled", "white")])

    # campos de texto
    st.element_create("campo", "image", img["campo"], ("focus", img["campo2"]),
                      border=8, sticky="nsew", width=24, height=24)
    st.layout("TEntry", [("campo", {"sticky": "nsew", "children": [
        ("Entry.padding", {"sticky": "nsew", "children": [
            ("Entry.textarea", {"sticky": "nsew"})]})]})])
    st.configure("TEntry", padding=(8, 2), foreground=TEXTO, insertcolor=TEXTO)

    # marco para las cajas grandes de texto
    st.element_create("caja", "image", img["campo"], border=8, sticky="nsew",
                      width=24, height=24)
    st.layout("Caja.TFrame", [("caja", {"sticky": "nsew"})])

    # bloques de la vista de Angie
    st.element_create("bloque", "image", img["bloque"], border=10, sticky="nsew",
                      width=30, height=30)
    st.layout("TLabelframe", [("bloque", {"sticky": "nsew"})])
    st.configure("TLabelframe", padding=4)
    st.configure("TLabelframe.Label", foreground=LILA_OSCURO, font=(LETRA, 10, "bold"))

    # tarjeta donde va cada pestaña
    st.element_create("tarjeta", "image", img["tarjeta"], border=16, sticky="nsew",
                      width=40, height=40)
    st.layout("Tarjeta.TFrame", [("tarjeta", {"sticky": "nsew"})])
    st.configure("Tarjeta.TFrame", background=FONDO)

    # pestañas
    st.element_create("pestana", "image", img["pestana"], ("selected", img["pestana2"]),
                      border=9, sticky="nsew", width=30, height=24)
    st.layout("TNotebook.Tab", [("pestana", {"sticky": "nsew", "children": [
        ("Notebook.padding", {"sticky": "nsew", "children": [
            ("Notebook.label", {"sticky": ""})]})]})])
    st.configure("TNotebook", background=FONDO, borderwidth=0, tabmargins=(2, 4, 0, 0),
                 bordercolor=FONDO, lightcolor=FONDO, darkcolor=FONDO)
    st.configure("TNotebook.Tab", background=FONDO, padding=(24, 9),
                 font=(LETRA, 12, "bold"))
    st.map("TNotebook.Tab", foreground=[("selected", "white")],
           background=[("selected", FONDO)], expand=[("selected", (0, 0, 0, 0))],
           padding=[("selected", (24, 9))])

    raiz.option_add("*Text.background", CAMPO)
    raiz.option_add("*Text.insertBackground", TEXTO)
    raiz.option_add("*Toplevel.background", FONDO)
    raiz.option_add("*Text.foreground", TEXTO)
    raiz.option_add("*Text.relief", "flat")
    raiz.option_add("*Text.borderWidth", 0)
    raiz.option_add("*Text.highlightThickness", 0)
    raiz.option_add("*Text.padX", 6)
    raiz.option_add("*Text.padY", 4)


def caja_texto(padre, **opciones):
    # tk.Text dentro de un marco redondeado
    marco = ttk.Frame(padre, style="Caja.TFrame", padding=6)
    texto = tk.Text(marco, **opciones)
    texto.pack(fill="both", expand=True)
    return marco, texto


class Tarjeta(ttk.Frame):
    # recuadro blanco con bordes redondeados
    def __init__(self, padre):
        super().__init__(padre, style="Tarjeta.TFrame", padding=16)
        self.cuerpo = ttk.Frame(self)
        self.cuerpo.pack(fill="both", expand=True)
