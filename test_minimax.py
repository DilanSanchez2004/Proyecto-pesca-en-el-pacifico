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

    # ------------------------------------------------------------------
    # Completar con los datos de la sección 4.1 del PDF y quitar el skip.
    @unittest.skip("Falta pegar el estado del ejemplo de la sección 4.1")
    def test_ejemplo_seccion_4_1(self):
        juego.configurar("base")        # o la variante que use el ejemplo
        e = juego.Estado(turno=0, zonas=(0, 0), peces=(0, 0, 0, 0, 0), puntos=(0, 0),
                         redes_usadas=(False, False))      # <- reemplazar por el estado del PDF
        self.assertAlmostEqual(minimax.valor(e), 5 / 6, delta=TOL)


if __name__ == "__main__":
    unittest.main()