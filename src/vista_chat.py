"""Chat seguro entre Ana y Beto, con un espía escuchando el canal."""
import tkinter as tk
from tkinter import ttk

import chat_logica
from estilo import BORDE, FONDO, LILA_OSCURO, ROJO, TEXTO, VERDE, caja_texto

GRIS = "#e9e9eb"  # burbuja del que está a la izquierda


class VistaChat(ttk.Frame):
    def __init__(self, padre, crear_selector):
        super().__init__(padre, padding=6)
        self.mensajes = []
        self.interceptado = None
        self._construir(crear_selector)

    def _construir(self, crear_selector):
        # ----- barra de ajustes -----
        ajustes = ttk.LabelFrame(self, padding=(12, 6))
        ajustes.pack(fill="x")
        ttk.Label(ajustes, text="⚙ Ajustes", foreground=LILA_OSCURO,
                  font=("Segoe UI", 11, "bold")).pack(side="left", padx=(0, 12))
        self.selector = crear_selector(ajustes)
        self.selector.clave.config(width=8)
        self.selector.pack(side="left")

        self.usar_hamming = tk.BooleanVar(value=True)
        ttk.Checkbutton(ajustes, text="Hamming",
                        variable=self.usar_hamming).pack(side="right")
        self.ruido = tk.DoubleVar(value=2.0)
        self.etiqueta_ruido = ttk.Label(ajustes, width=5)
        self.etiqueta_ruido.pack(side="right", padx=(4, 10))
        ttk.Scale(ajustes, from_=0, to=8, variable=self.ruido, length=100,
                  command=lambda _: self._mostrar_ruido()).pack(side="right")
        ttk.Label(ajustes, text="Mala señal:").pack(side="right", padx=(0, 6))
        self._mostrar_ruido()

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill="both", expand=True, pady=(8, 0))

        # ----- conversación -----
        izq = ttk.Frame(cuerpo)
        izq.pack(side="left", fill="both", expand=True)
        self.aviso = ttk.Label(izq, text="", foreground=ROJO)
        self.aviso.pack(side="bottom", anchor="w")

        envio = ttk.Frame(izq)
        envio.pack(side="bottom", fill="x")
        ttk.Label(envio, text="Escribe:").pack(side="left")
        self.quien = tk.StringVar(value="Ana")
        for nombre in ("Ana", "Beto"):
            ttk.Radiobutton(envio, text=nombre, value=nombre,
                            variable=self.quien).pack(side="left", padx=2)
        ttk.Button(envio, text="Enviar", command=self.enviar).pack(side="right")
        self.entrada = ttk.Entry(envio, width=20)
        self.entrada.pack(side="left", padx=6, fill="x", expand=True)
        self.entrada.bind("<Return>", lambda _: self.enviar())

        telefono = tk.Frame(izq, bg="white", highlightthickness=1,
                            highlightbackground=BORDE)
        telefono.pack(fill="both", expand=True, pady=(0, 8))
        tk.Label(telefono, text="Ana  ⇄  Beto", bg=FONDO, fg=TEXTO, pady=6,
                 font=("Segoe UI", 11, "bold")).pack(fill="x")
        self.chat = tk.Canvas(telefono, bg="white", width=540, height=360,
                              highlightthickness=0)
        self.chat.pack(fill="both", expand=True)
        self.chat.bind("<Configure>", lambda _: self._redibujar())
        self.chat.bind("<MouseWheel>", self._rueda)

        # ----- espía -----
        der = ttk.LabelFrame(cuerpo, padding=10)
        der.pack(side="left", fill="y", padx=(10, 0))
        ttk.Label(der, text="El espía", font=("Segoe UI", 14, "bold"),
                  foreground=LILA_OSCURO).pack(anchor="w")
        ttk.Label(der, text="Último mensaje interceptado:").pack(anchor="w")
        marco, self.captura = caja_texto(der, height=3, width=30, wrap="word",
                                         state="disabled", font=("Consolas", 11))
        marco.pack(fill="x")
        self.btn_hackear = ttk.Button(der, text="Hackear",
                                      command=self.hackear, state="disabled")
        self.btn_hackear.pack(pady=6)
        marco, self.intentos = caja_texto(der, height=7, width=30, wrap="none",
                                          state="disabled", font=("Consolas", 10))
        self.intentos.tag_config("mejor", background="#ffe082")
        self.veredicto = ttk.Label(der, text="", wraplength=250,
                                   font=("Segoe UI", 10, "bold"))
        self.veredicto.pack(anchor="w", pady=(0, 6))
        marco.pack(fill="both", expand=True)

    def _mostrar_ruido(self):
        self.etiqueta_ruido.config(text=f"{self.ruido.get():.1f}%")

    @staticmethod
    def _poner(caja, texto):
        caja.config(state="normal")
        caja.delete("1.0", "end")
        caja.insert("1.0", texto)
        caja.config(state="disabled")

    # ---------- acciones ----------
    def enviar(self):
        mensaje = self.entrada.get().strip()
        if not mensaje:
            return
        metodo, clave = self.selector.valores()
        try:
            info = chat_logica.transmitir(mensaje, metodo, clave,
                                          self.ruido.get() / 100,
                                          self.usar_hamming.get())
        except ValueError:
            self.aviso.config(text="Clave inválida: César usa un número y Vigenère una palabra.")
            return
        self.aviso.config(text="")
        info.update(metodo=metodo, clave=clave, quien=self.quien.get())
        self.mensajes.append(info)
        self._redibujar()
        self.entrada.delete(0, "end")

        self.interceptado = info
        self._poner(self.captura, info["texto_canal"])
        self._poner(self.intentos, "")
        self.veredicto.config(text="")
        self.btn_hackear.config(state="normal")

    # ---------- burbujas ----------
    def _rueda(self, evento):
        if self.chat.yview() != (0.0, 1.0):
            self.chat.yview_scroll(-1 if evento.delta > 0 else 1, "units")

    def _rectangulo_redondo(self, x1, y1, x2, y2, r, color):
        puntos = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
                  x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
                  x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
                  x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
        return self.chat.create_polygon(puntos, smooth=True, fill=color, outline="")

    def _redibujar(self):
        c = self.chat
        c.delete("all")
        ancho = c.winfo_width()
        if ancho < 50:  # la ventana todavía no se dibuja
            ancho = int(c.cget("width"))
        y = 10
        for i, info in enumerate(self.mensajes):
            y = self._burbuja(i, info, y, ancho)
        c.config(scrollregion=(0, 0, ancho, max(y, c.winfo_height())))
        c.yview_moveto(1.0)

    def _burbuja(self, i, info, y, ancho):
        c = self.chat
        mia = info["quien"] == "Ana"  # Ana a la derecha, Beto a la izquierda
        color, letra = (LILA_OSCURO, "white") if mia else (GRIS, "#111111")
        ancla = "ne" if mia else "nw"
        x = ancho - 22 if mia else 22

        c.create_text(x, y, text=info["quien"], anchor=ancla, fill="#8e8e93",
                      font=("Segoe UI", 8))
        texto = c.create_text(x, y + 25, text=info["final"], anchor=ancla, fill=letra,
                              width=int(ancho * 0.65), font=("Segoe UI", 12))
        x1, y1, x2, y2 = c.bbox(texto)
        fondo = self._rectangulo_redondo(x1 - 12, y1 - 7, x2 + 12, y2 + 7, 18, color)
        c.tag_lower(fondo, texto)

        bien = info["final"] == info["original"]
        estado = "Entregado" if bien else "Llegó dañado"
        pie = y2 + 11
        borde = ancho - 12 if mia else 12
        enlace = c.create_text(borde, pie, text="ver qué pasó", anchor=ancla,
                               fill=LILA_OSCURO, font=("Segoe UI", 8, "underline"))
        ex1, _, ex2, ey2 = c.bbox(enlace)
        c.create_text(ex1 - 6 if mia else ex2 + 6, pie, text=estado, anchor=ancla,
                      fill="#8e8e93" if bien else ROJO, font=("Segoe UI", 8, "bold"))
        c.tag_bind(enlace, "<Button-1>", lambda _: self.ver_detalle(i))
        c.tag_bind(enlace, "<Enter>", lambda _: c.config(cursor="hand2"))
        c.tag_bind(enlace, "<Leave>", lambda _: c.config(cursor=""))
        return ey2 + 12

    def texto_detalle(self, info):
        modo = "con Hamming" if info["usar_hamming"] else "sin Hamming"
        lineas = [
            f"Mensaje original:   {info['original']}",
            f"Cifrado:            {info['cifrado']}",
            f"Bits enviados:      {len(info['enviado'])} ({modo})",
            f"Bits dañados:       {len(info['danados'])}",
            f"Bloques corregidos: {info['corregidos']}",
            f"Llegó (cifrado):    {info['texto_canal']}",
            f"Descifrado:         {info['final']}",
        ]
        return "\n".join(lineas)

    def ver_detalle(self, i):
        ventana = tk.Toplevel(self)
        ventana.title("¿Qué pasó con el mensaje?")
        marco, texto = caja_texto(ventana, height=9, width=64, font=("Consolas", 11),
                                  wrap="word")
        texto.insert("1.0", self.texto_detalle(self.mensajes[i]))
        texto.config(state="disabled")
        marco.pack(padx=12, pady=12, fill="both", expand=True)

    def hackear(self):
        info = self.interceptado
        pruebas = chat_logica.fuerza_bruta_cesar(info["texto_canal"])
        c = self.intentos
        c.config(state="normal")
        c.delete("1.0", "end")
        for n, (k, texto) in enumerate(pruebas):
            c.insert("end", f"k={k:>2}  {texto}\n", "mejor" if n == 0 else ())
        c.config(state="disabled")
        # solo la simulación conoce el original, para decir si el espía acertó
        if pruebas[0][1] == info["original"]:
            self.veredicto.config(text="¡Mensaje descubierto! César tiene muy pocas claves.",
                                  foreground=ROJO)
        elif any(t == info["original"] for _, t in pruebas):
            self.veredicto.config(text="El original está en la lista: el espía puede "
                                  "encontrarlo leyéndola.", foreground=ROJO)
        else:
            self.veredicto.config(text="Este ataque no recuperó el mensaje original.",
                                  foreground=VERDE)
