"""Experimento 4: comparación entre el juego base y las variantes A y B.

Ambos jugadores usan minimax (ia.elegir_accion: la persona minimiza, el PNJ
maximiza). Se juegan N partidas por juego y se mide:

  - Todos los juegos: valor del estado inicial V0, resultado promedio y
    reparto de victorias, primera acción óptima de la persona.
  - Variante A (carnada): en qué zonas y en qué turnos se usa la carnada.
  - Variante B (mal tiempo): visitas al Arrecife y a Mar abierto (también en
    el base, para comparar) y cuántas tormentas ocurren.
  - Efecto de la caché: nodos del primer cálculo con y sin caché.

Uso:  python experimento4.py [partidas] [semilla]     (por defecto 10000 y 2024)
"""
import random
import sys
import time
from collections import Counter

import ia
import juego
import minimax

ZONAS_RIESGO = (juego.ARRECIFE, juego.MAR_ABIERTO)
JUGADORES = ("Persona", "PNJ")


def nombre_accion(accion):
    destino, metodo = accion
    return juego.NOMBRES[destino] + (f", {metodo}" if metodo else " (sin pescar)")


def jugar_partida(rng):
    """Una partida minimax contra minimax. Devuelve (utilidad, lista de jugadas)."""
    estado = juego.estado_inicial()
    jugadas = []   # (turno, jugador, accion, hubo_tormenta)
    while not juego.es_terminal(estado):
        jugador = juego.quien_juega(estado)
        accion = ia.elegir_accion(estado)["accion"]
        lista = juego.resultados(estado, accion)
        nuevo = rng.choices([s for p, s in lista], weights=[p for p, s in lista])[0]
        destino, metodo = accion
        tormenta = metodo is not None and destino != juego.PUERTO and nuevo.zonas[jugador] == juego.PUERTO
        jugadas.append((estado.turno, jugador, accion, tormenta))
        estado = nuevo
    return juego.utilidad(estado), jugadas


def tabla(titulo, filas, cabecera):
    print(f"\n  {titulo}")
    anchos = [max(len(str(f[i])) for f in [cabecera] + filas) + 2 for i in range(len(cabecera))]
    for fila in [cabecera] + filas:
        print("  " + "".join(f"{str(c):<{anchos[i]}}" if i == 0 else f"{str(c):>{anchos[i]}}"
                             for i, c in enumerate(fila)))


def experimento(variante, partidas, semilla):
    # Cambiar de variante reinicia la caché (el mismo estado vale distinto en cada juego)
    ia.configurar_variante(variante)
    estado0 = juego.estado_inicial()
    v0 = minimax.valor(estado0)
    primera = ia.elegir_accion(estado0)["accion"]

    rng = random.Random(semilla)
    inicio = time.time()
    res = []
    visitas = Counter()    # (jugador, zona) -> veces que fue elegida como destino
    visitas_t = Counter()  # (turno, zona de riesgo) -> visitas
    carnadas = Counter()   # (jugador, zona, turno) -> usos
    partidas_con_carnada = 0
    tormentas = Counter()  # jugador -> tormentas
    for _ in range(partidas):
        u, jugadas = jugar_partida(rng)
        res.append(u)
        usada = False
        for turno, jugador, (destino, metodo), tormenta in jugadas:
            visitas[(jugador, destino)] += 1
            if destino in ZONAS_RIESGO:
                visitas_t[(turno, destino)] += 1
            if metodo == "carnada":
                carnadas[(jugador, destino, turno)] += 1
                usada = True
            if tormenta:
                tormentas[jugador] += 1
        partidas_con_carnada += usada
    t = time.time() - inicio

    n = partidas
    print(f"\n{'=' * 78}\nJuego {variante}   ({n} partidas minimax vs minimax, semilla {semilla}, {t:.1f} s)\n{'=' * 78}")
    print(f"  V0 = {v0:+.4f}   promedio = {sum(res) / n:+.4f}   "
          f"PNJ gana {100 * res.count(1) / n:.1f} %, empates {100 * res.count(0) / n:.1f} %, "
          f"persona gana {100 * res.count(-1) / n:.1f} %")
    print(f"  Primera acción óptima de la persona: {nombre_accion(primera)}")

    # Visitas al Arrecife y Mar abierto (promedio por partida), en todos los juegos
    filas = []
    for z in ZONAS_RIESGO:
        filas.append([juego.NOMBRES[z]] + [f"{visitas[(j, z)] / n:.3f}" for j in (0, 1)]
                     + [f"{(visitas[(0, z)] + visitas[(1, z)]) / n:.3f}"])
    tabla("Visitas por partida a las zonas de riesgo", filas, ["Zona", "Persona", "PNJ", "Total"])
    filas = [[f"Turno {t + 1} ({JUGADORES[t % 2]})"] + [f"{visitas_t[(t, z)] / n:.3f}" for z in ZONAS_RIESGO]
             for t in range(6)]
    tabla("Visitas por turno (promedio por partida)", filas, ["Turno"] + [juego.NOMBRES[z] for z in ZONAS_RIESGO])

    if variante == "A":
        total = sum(carnadas.values())
        print(f"\n  Carnada: se usa en {100 * partidas_con_carnada / n:.1f} % de las partidas "
              f"({total / n:.3f} usos por partida)")
        filas = []
        for (j, z, t_), c in sorted(carnadas.items(), key=lambda x: (x[0][0], x[0][2], x[0][1])):
            filas.append([f"{JUGADORES[j]}, turno {t_ + 1}", juego.NOMBRES[z], f"{c}", f"{100 * c / n:.1f} %"])
        tabla("Dónde y cuándo se usa la carnada", filas, ["Quién y turno", "Zona", "Usos", "% partidas"])
    if variante == "B":
        print(f"\n  Tormentas por partida: persona {tormentas[0] / n:.3f}, PNJ {tormentas[1] / n:.3f}")

    return {"v0": v0, "prom": sum(res) / n,
            "riesgo": sum(visitas[(j, z)] for j in (0, 1) for z in ZONAS_RIESGO) / n}


def efecto_cache():
    print(f"\n{'=' * 78}\nEfecto de la caché (primer cálculo del valor de las acciones iniciales)\n{'=' * 78}")
    filas = []
    for v in ("base", "A", "B"):
        ia.configurar_variante(v, usar_cache=False)
        sin = ia.elegir_accion(juego.estado_inicial())
        ia.configurar_variante(v, usar_cache=True)
        con = ia.elegir_accion(juego.estado_inicial())
        assert sin["accion"] == con["accion"]
        assert all(abs(a[1] - b[1]) < 1e-12 for a, b in zip(sin["valores"], con["valores"]))
        filas.append([v, f"{sin['nodos']:,}", f"{sin['tiempo']:.2f} s", f"{con['nodos']:,}",
                      f"{con['tiempo']:.2f} s", f"{len(minimax.valor):,}"])
    tabla("Nodos y tiempo", filas, ["Juego", "Nodos sin caché", "Tiempo", "Nodos con caché", "Tiempo", "Estados en caché"])
    print("\n  (con y sin caché los valores y la acción elegida son idénticos)")


def main():
    partidas = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    semilla = int(sys.argv[2]) if len(sys.argv) > 2 else 2024
    resumen = {v: experimento(v, partidas, semilla) for v in ("base", "A", "B")}

    print(f"\n{'=' * 78}\nResumen\n{'=' * 78}")
    filas = [[v, f"{r['v0']:+.4f}", f"{r['prom']:+.4f}", f"{r['riesgo']:.3f}"] for v, r in resumen.items()]
    tabla("Comparación", filas, ["Juego", "V0", "Promedio", "Visitas riesgo/partida"])

    efecto_cache()


if __name__ == "__main__":
    main()
