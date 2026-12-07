"""Experimento 3: tres PNJ (minimax, voraz, aleatorio) contra dos personas simuladas
(aleatoria y voraz), en el juego base y en la variante elegida.

Se juegan N partidas por combinación (por defecto 1000). Los resultados son desde
el punto de vista del PNJ: +1 gana el PNJ, 0 empate, -1 gana la persona.

Uso:  python experimento3.py [partidas] [semilla_base]     (por defecto 1000 y 2026)
Salida: tabla en pantalla y resultados/experimento3.csv
"""
import csv
import math
import os
import random
import sys
import time

import juego
import minimax
from pnj_simple import pnj_aleatorio, pnj_voraz

# ---------------------------------------------------------------- minimax con caché
_valor_sin_cache = minimax.valor


def nueva_cache():
    """Caché propia de cada variante: un estado del juego base y uno de la variante
    pueden ser idénticos, pero su valor no es el mismo. Se llama justo después de
    juego.configurar(...)."""
    memo = {}

    def valor_con_cache(estado):
        if estado not in memo:
            memo[estado] = _valor_sin_cache(estado)
        return memo[estado]

    minimax.valor = valor_con_cache


def pnj_minimax(estado, rng):
    """PNJ óptimo: elige la acción de mayor valor esperado (empate: la primera).

    Si el grupo ya tiene ia.elegir_accion, basta con reemplazar el cuerpo por
    `return ia.elegir_accion(estado)`; el resto del experimento no cambia.
    """
    acciones = juego.acciones_legales(estado)
    valores = [minimax.valor_accion(estado, a) for a in acciones]
    return acciones[valores.index(max(valores))]


PNJS = {"minimax": pnj_minimax, "voraz": pnj_voraz, "aleatorio": pnj_aleatorio}
PERSONAS = {"aleatoria": pnj_aleatorio, "voraz": pnj_voraz}


# ------------------------------------------------------------------------ partidas
def jugar_partida(politica_persona, politica_pnj, rng):
    """Una partida completa. Devuelve (utilidad, puntos_persona, puntos_pnj)."""
    e = juego.estado_inicial()
    while not juego.es_terminal(e):
        if juego.quien_juega(e) == 0:
            accion = politica_persona(e, rng)
        else:
            accion = politica_pnj(e, rng)
        lista = juego.resultados(e, accion)
        e = rng.choices([s for p, s in lista], weights=[p for p, s in lista])[0]
    return juego.utilidad(e), e.puntos[0], e.puntos[1]


def combinacion(variante, nombre_pnj, nombre_persona, partidas, semilla_base):
    inicio = time.time()
    res = []
    for i in range(partidas):
        # Una semilla distinta por variante, combinación y partida (reproducible).
        rng = random.Random(f"{semilla_base}|{variante}|{nombre_pnj}|{nombre_persona}|{i}")
        res.append(jugar_partida(PERSONAS[nombre_persona], PNJS[nombre_pnj], rng))
    util = [r[0] for r in res]
    media = sum(util) / partidas
    var = sum((u - media) ** 2 for u in util) / (partidas - 1)
    return {
        "juego": variante, "pnj": nombre_pnj, "persona": nombre_persona, "partidas": partidas,
        "gana_pnj": util.count(1), "empates": util.count(0), "gana_persona": util.count(-1),
        "utilidad_promedio": round(media, 4),
        "error_estandar": round(math.sqrt(var / partidas), 4),
        "puntos_persona": round(sum(r[1] for r in res) / partidas, 3),
        "puntos_pnj": round(sum(r[2] for r in res) / partidas, 3),
        "tiempo_s": round(time.time() - inicio, 2),
    }


def main(partidas=1000, semilla_base=2026):
    filas = []
    print(f"Experimento 3: {partidas} partidas por combinación, semilla base {semilla_base}")
    cab = (f"{'juego':6}{'PNJ':11}{'persona':11}{'gana PNJ':>9}{'empates':>9}{'gana pers.':>11}"
           f"{'util. prom.':>12}{'±ee':>8}{'pts pers.':>10}{'pts PNJ':>9}{'t (s)':>7}")
    for variante in juego.VARIANTES_VALIDAS:
        juego.configurar(variante)
        nueva_cache()
        print("\n" + cab)
        for nombre_pnj in PNJS:
            for nombre_persona in PERSONAS:
                f = combinacion(variante, nombre_pnj, nombre_persona, partidas, semilla_base)
                filas.append(f)
                print(f"{f['juego']:6}{f['pnj']:11}{f['persona']:11}{f['gana_pnj']:9d}{f['empates']:9d}"
                      f"{f['gana_persona']:11d}{f['utilidad_promedio']:+12.4f}{f['error_estandar']:8.4f}"
                      f"{f['puntos_persona']:10.3f}{f['puntos_pnj']:9.3f}{f['tiempo_s']:7.2f}", flush=True)
    os.makedirs("resultados", exist_ok=True)
    ruta = os.path.join("resultados", "experimento3.csv")
    with open(ruta, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"\nResultados guardados en {ruta}")


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
    main(n, s)