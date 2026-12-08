import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import chat_logica  # noqa: E402


class TestChat(unittest.TestCase):
    def test_sin_ruido_llega_igual(self):
        for hamming in (True, False):
            for metodo, clave in (("cesar", "3"), ("vigenere", "CLAVE")):
                r = chat_logica.transmitir("Hola Beto, ñandú 18", metodo, clave,
                                           0.0, hamming)
                self.assertEqual(r["final"], "Hola Beto, ñandú 18")

    def test_con_todos_los_bits_sanos_no_corrige_nada(self):
        r = chat_logica.transmitir("Hola", "cesar", "3")
        self.assertEqual((r["danados"], r["corregidos"]), ([], 0))

    def test_espia_rompe_cesar(self):
        mensaje = "Nos vemos hoy en la biblioteca"
        r = chat_logica.transmitir(mensaje, "cesar", "7")
        self.assertEqual(chat_logica.fuerza_bruta_cesar(r["texto_canal"])[0], (7, mensaje))

    def test_fuerza_bruta_cesar_no_rompe_vigenere(self):
        mensaje = "Nos vemos hoy en la biblioteca"
        r = chat_logica.transmitir(mensaje, "vigenere", "CLAVE")
        textos = [t for _, t in chat_logica.fuerza_bruta_cesar(r["texto_canal"])]
        self.assertNotIn(mensaje, textos)


if __name__ == "__main__":
    unittest.main()
