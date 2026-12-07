"""Pruebas del minimax contra cálculos independientes hechos con fracciones exactas.

Ejecutar:  python -m unittest test_minimax -v
"""
import unittest
from fractions import Fraction

import arbol_dos_turnos as arbol
import juego
import minimax

TOL = 1e-9


class TestMinimax(unittest.TestCase):
    def setUp(self):
        juego.configurar("base")

    def test_ejemplo_dos_turnos_variante_A(self):
        """Estado calculado a mano: la persona pesca con anzuelo en Mar abierto o se
        va a Arrecife; el PNJ responde con carnada en Bahía (prob. 5/6).

        anzuelo en Mar abierto: 1/6 * (-1) + 5/6 * (5/6) = 19/36
        ir a Arrecife (sin pescar): 5/6
        La persona (MIN) elige el menor: 19/36.
        """
        juego.configurar("A")
        e = juego.Estado(turno=4, zonas=(juego.MAR_ABIERTO, juego.PUERTO),
                         peces=(0, 0, 2, 0, 1), puntos=(3, 3),
                         redes_usadas=(True, True), carnadas=(0, 1))
        self.assertAlmostEqual(minimax.valor(e), 19 / 36, delta=TOL)

    def test_minimax_coincide_con_calculo_exacto(self):
        """minimax.valor (floats) debe coincidir con arbol_dos_turnos.valor (Fraction)."""
        juego.configurar("A")
        e = juego.Estado(turno=4, zonas=(juego.MANGLAR, juego.BAHIA),
                         peces=(0, 2, 3, 4, 1), puntos=(3, 4),
                         redes_usadas=(True, True), carnadas=(1, 1))
        self.assertAlmostEqual(minimax.valor(e), float(arbol.valor(e)), delta=TOL)

    def test_estado_terminal_es_su_utilidad(self):
        e = juego.Estado(turno=6, zonas=(1, 1), peces=(0, 0, 0, 0, 0), puntos=(2, 5),
                         redes_usadas=(True, True))
        self.assertEqual(minimax.valor(e), 1)

    def test_ejemplo_seccion_4_1(self):
        """Ejemplo del PDF: turno 6, empate 2-2, PNJ en Manglar (1 pez), persona en
        Mar abierto, 4 peces en Arrecife, PNJ sin red. Debe dar 5/6 (quedarse en Manglar)."""
        juego.configurar("base")
        e = juego.Estado(turno=5, zonas=(juego.MAR_ABIERTO, juego.MANGLAR),
                         peces=(0, 1, 3, 4, 1), puntos=(2, 2),
                         redes_usadas=(True, True))
        self.assertAlmostEqual(minimax.valor(e), 5 / 6, delta=TOL)

    def test_variante_B_tormenta(self):
        """Último turno, empate 3-3, el PNJ solo puede pescar en Arrecife (anzuelo, 1/2).

        Captura (1/2): 6-3; con tormenta (1/4) queda 5-3, gana igual    -> +1
        Falla   (1/2): 3-3; sin tormenta (3/4) empate 0, con tormenta (1/4) 2-3 -> -1/4
        Valor = 1/2 * 1 + 1/2 * (-1/4) = 3/8   (en el juego base sería 1/2)
        """
        e = juego.Estado(turno=5, zonas=(juego.PUERTO, juego.ARRECIFE),
                         peces=(0, 0, 0, 2, 0), puntos=(3, 3),
                         redes_usadas=(True, True))
        juego.configurar("base")
        self.assertAlmostEqual(minimax.valor(e), 1 / 2, delta=TOL)
        juego.configurar("B")
        self.assertAlmostEqual(minimax.valor(e), 3 / 8, delta=TOL)


if __name__ == "__main__":
    unittest.main()