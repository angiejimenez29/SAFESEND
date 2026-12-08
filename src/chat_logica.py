"""Lógica del chat seguro: transmisión de un mensaje y ataque del espía."""
import cifrado
import hamming
import ruido

# frecuencia (%) aproximada de las letras A-Z en español
FRECUENCIAS = [12.5, 1.4, 4.7, 5.9, 13.7, 0.7, 1.0, 0.7, 6.3, 0.4, 0.1, 5.0, 3.2,
               7.0, 8.7, 2.5, 0.9, 6.9, 8.0, 4.6, 3.9, 0.9, 0.1, 0.2, 0.9, 0.5]

PALABRAS = {"a", "al", "como", "con", "de", "del", "el", "en", "es", "esta", "hola",
            "la", "las", "lo", "los", "me", "mi", "no", "nos", "para", "por", "que",
            "se", "si", "te", "tu", "un", "una", "y", "ya", "yo", "examen", "nota",
            "clave", "hoy", "nos", "vemos", "bien", "gracias"}


def transmitir(mensaje, metodo, clave, p=0.0, usar_hamming=True, semilla=None):
    """Envía un mensaje por el canal con ruido y devuelve todo lo que pasó."""
    cifrado_txt = cifrado.cifrar(mensaje, metodo, clave)
    bits = hamming.texto_a_bits(cifrado_txt)
    enviado = hamming.codificar(bits) if usar_hamming else bits
    recibido, danados = ruido.ruido_probabilidad(enviado, p, semilla)
    if usar_hamming:
        datos, corregidos = hamming.decodificar(recibido)
    else:
        datos, corregidos = recibido, 0
    texto_canal = hamming.bits_a_texto(datos)
    return {
        "original": mensaje,
        "cifrado": cifrado_txt,
        "usar_hamming": usar_hamming,
        "enviado": enviado,
        "recibido": recibido,
        "danados": danados,
        "corregidos": corregidos,
        "texto_canal": texto_canal,  # lo que ve el espía y lo que recibe el otro
        "final": cifrado.descifrar(texto_canal, metodo, clave),
    }


def puntaje(texto):
    """Qué tanto se parece un texto al español (más alto = más parecido)."""
    letras = [c for c in texto.lower() if "a" <= c <= "z"]
    if not letras:
        return 0.0
    frecuencia = sum(FRECUENCIAS[ord(c) - ord("a")] for c in letras) / len(letras)
    palabras = "".join(c if c.isalpha() else " " for c in texto.lower()).split()
    conocidas = sum(1 for w in palabras if w in PALABRAS)
    return frecuencia + 10 * conocidas


def fuerza_bruta_cesar(texto):
    """Prueba las 26 claves de César. Devuelve [(k, texto)] del más al menos probable."""
    pruebas = [(k, cifrado.cesar_descifrar(texto, k)) for k in range(26)]
    return sorted(pruebas, key=lambda par: puntaje(par[1]), reverse=True)
