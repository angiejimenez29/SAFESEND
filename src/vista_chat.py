"""Chat seguro entre Ana y Beto, con un espía escuchando el canal."""
import tkinter as tk
from tkinter import ttk

import chat_logica
from estilo import LILA, LILA_OSCURO, ROJO, VERDE, caja_texto


class VistaChat(ttk.Frame):
    def __init__(self, padre, crear_selector):
        super().__init__(padre, padding=6)
        self.mensajes = []
        self.interceptado = None
        self._construir(crear_selector)

    def _construir(self, crear_selector):
        ttk.Label(self, text="Chat seguro", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(self, text="Ana y Beto comparten la clave. El espía no la conoce.").pack(anchor="w")

        self.selector = crear_selector(self)
        self.selector.pack(anchor="w", pady=6)

        canal = ttk.Frame(self)
        canal.pack(anchor="w")
        ttk.Label(canal, text="Mala señal:").pack(side="left")
        self.ruido = tk.DoubleVar(value=2.0)
        ttk.Scale(canal, from_=0, to=8, variable=self.ruido, length=180,
                  command=lambda _: self._mostrar_ruido()).pack(side="left", padx=6)
        self.etiqueta_ruido = ttk.Label(canal, width=18)
        self.etiqueta_ruido.pack(side="left")
        self.usar_hamming = tk.BooleanVar(value=True)
        ttk.Checkbutton(canal, text="Proteger con Hamming",
                        variable=self.usar_hamming).pack(side="left", padx=8)
        self._mostrar_ruido()

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill="both", expand=True, pady=8)

        # ----- conversación -----
        izq = ttk.Frame(cuerpo)
        izq.pack(side="left", fill="both", expand=True)
        marco, self.chat = caja_texto(izq, height=16, width=48, wrap="word",
                                      state="disabled", font=("Segoe UI", 12))
        marco.pack(fill="both", expand=True)
        self.chat.tag_config("Ana", justify="left", background=LILA,
                             lmargin1=4, lmargin2=4, rmargin=70)
        self.chat.tag_config("Beto", justify="right", background="#d7efdc",
                             lmargin1=70, lmargin2=70, rmargin=4)
        self.chat.tag_config("pie_Ana", justify="left", font=("Segoe UI", 9))
        self.chat.tag_config("pie_Beto", justify="right", font=("Segoe UI", 9))

        envio = ttk.Frame(izq)
        envio.pack(fill="x", pady=(8, 0))
        self.quien = tk.StringVar(value="Ana")
        for nombre in ("Ana", "Beto"):
            ttk.Radiobutton(envio, text=nombre, value=nombre,
                            variable=self.quien).pack(side="left")
        self.entrada = ttk.Entry(envio, width=26)
        self.entrada.pack(side="left", padx=6, fill="x", expand=True)
        self.entrada.bind("<Return>", lambda _: self.enviar())
        ttk.Button(envio, text="Enviar", command=self.enviar).pack(side="left")

        self.aviso = ttk.Label(izq, text="", foreground=ROJO)
        self.aviso.pack(anchor="w")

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
        self.etiqueta_ruido.config(text=f"{self.ruido.get():.1f}% de bits")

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
        info.update(metodo=metodo, clave=clave)
        self.mensajes.append(info)
        self._agregar_burbuja(len(self.mensajes) - 1, self.quien.get(), info)
        self.entrada.delete(0, "end")

        self.interceptado = info
        self._poner(self.captura, info["texto_canal"])
        self._poner(self.intentos, "")
        self.veredicto.config(text="")
        self.btn_hackear.config(state="normal")

    def _agregar_burbuja(self, i, quien, info):
        otro = "Beto" if quien == "Ana" else "Ana"
        if info["final"] == info["original"]:
            estado = f"✓ llegó bien a {otro}"
        else:
            estado = f"✗ llegó dañado a {otro}"
        enlace = f"ver{i}"
        c = self.chat
        c.config(state="normal")
        c.insert("end", f" {quien}: {info['final']} \n", quien)
        c.insert("end", f"{estado}  ·  ", f"pie_{quien}")
        c.insert("end", "ver qué pasó", (f"pie_{quien}", enlace))
        c.insert("end", "\n\n", f"pie_{quien}")
        c.tag_config(enlace, underline=True, foreground=LILA_OSCURO)
        c.tag_bind(enlace, "<Button-1>", lambda _: self.ver_detalle(i))
        c.tag_bind(enlace, "<Enter>", lambda _: c.config(cursor="hand2"))
        c.tag_bind(enlace, "<Leave>", lambda _: c.config(cursor=""))
        c.config(state="disabled")
        c.see("end")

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
