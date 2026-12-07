"""Experimento 2: minimax contra minimax.

El PNJ elige la acción de mayor valor y la persona la de menor valor.
Se juegan N partidas por juego y se comprueba que el promedio de los
resultados (+1, 0, -1) se acerca al valor del estado inicial.

Uso:  python experimento2.py [partidas] [semilla]     (por defecto 10000 y 2024)
"""
import math
import random
import sys
import time

import juego
import minimax

_valor_sin_cache = minimax.valor


def activar_cache():
    """Caché provisional (la definitiva va en ia.py): envuelve valor sin modificarlo.

    Se crea un diccionario nuevo en cada variante: un estado del juego base y
    uno de la variante B son idénticos, pero su valor no es el mismo.
    """
    memo = {}

    def valor_con_cache(estado):
        if estado not in memo:
            memo[estado] = _valor_sin_cache(estado)
        return memo[estado]

    minimax.valor = valor_con_cache


def mejor_accion(estado):
    """PNJ: mayor valor; persona: menor valor. Empate: la primera en acciones_legales."""
    acciones = juego.acciones_legales(estado)
    valores = [minimax.valor_accion(estado, a) for a in acciones]
    if juego.quien_juega(estado) == minimax.PNJ:
        objetivo = max(valores)
    else:
        objetivo = min(valores)
    return acciones[valores.index(objetivo)]


def jugar_partida(rng):
    estado = juego.estado_inicial()
    while not juego.es_terminal(estado):
        accion = mejor_accion(estado)
        # El dado se simula solo para jugar la partida; minimax usa probabilidades exactas
        lista = juego.resultados(estado, accion)
        estado = rng.choices([s for p, s in lista], weights=[p for p, s in lista])[0]
    return juego.utilidad(estado)


def experimento(variante, partidas, semilla):
    juego.configurar(variante)
    activar_cache()
    rng = random.Random(semilla)

    v0 = minimax.valor(juego.estado_inicial())
    inicio = time.time()
    res = [jugar_partida(rng) for _ in range(partidas)]
    t = time.time() - inicio

    promedio = sum(res) / partidas
    # Error estándar del promedio: el 95 % de las veces |promedio - V0| < 1.96 * ee
    var = sum((r - promedio) ** 2 for r in res) / (partidas - 1)
    ee = math.sqrt(var / partidas)
    dif = promedio - v0

    print(f"\n=== Juego {variante} ===")
    print(f"Valor del estado inicial V0 : {v0:+.4f}")
    print(f"Promedio de {partidas} partidas  : {promedio:+.4f}")
    print(f"  PNJ gana {res.count(1)}, empates {res.count(0)}, persona gana {res.count(-1)}")
    print(f"Diferencia promedio - V0    : {dif:+.4f}")
    print(f"Intervalo 95 % del promedio : [{promedio - 1.96 * ee:+.4f}, {promedio + 1.96 * ee:+.4f}]"
          f"  -> {'contiene' if abs(dif) <= 1.96 * ee else 'NO contiene'} a V0")
    print(f"Tiempo: {t:.1f} s")


if __name__ == "__main__":
    partidas = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    semilla = int(sys.argv[2]) if len(sys.argv) > 2 else 2024
    print(f"Minimax contra minimax, {partidas} partidas por juego, semilla {semilla}")
    for variante in juego.VARIANTES_VALIDAS:  # las variantes que el grupo dejó activas
        experimento(variante, partidas, semilla)
