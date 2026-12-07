"""Interfaz de consola: la persona juega contra el PNJ minimax.

Uso:
    python consola.py                          (menú interactivo)
    python consola.py --variante A --semilla 7
    python consola.py --variante B --sin-analisis

La persona juega primero (jugador 0) y el PNJ segundo (jugador 1).
La semilla controla el dado: la misma semilla y las mismas decisiones dan la misma partida.
"""
import argparse
import random

import ia
import juego
import minimax

TURNOS_TOTALES = 6

DESCRIPCION = {
    "base": "Juego base",
    "A": "Variante A (carnada: una vez por jugador, baja el umbral del anzuelo en 1)",
    "B": "Variante B (mal tiempo: en Arrecife y Mar abierto, 1/4 de tormenta: vuelves al Puerto y pierdes 1 punto)",
}


# ----------------------------------------------------------------------------
# Presentación
# ----------------------------------------------------------------------------
def nombre_accion(accion):
    destino, metodo = accion
    return juego.NOMBRES[destino] + (f", {metodo}" if metodo else " (sin pescar)")


def casilla(estado, z):
    """Texto de una zona: nombre, peces y quién está allí."""
    quien = "".join(m for m, j in (("P", 0), ("N", 1)) if estado.zonas[j] == z)
    marca = f" [{quien}]" if quien else ""
    peces = "" if z == juego.PUERTO else f" {estado.peces[z]}🐟"
    return f"{juego.NOMBRES[z]}{peces}{marca}"


def mostrar_estado(estado):
    c = [casilla(estado, z) for z in range(5)]
    print("\n" + "=" * 62)
    if juego.es_terminal(estado):
        print("Estado final   [P]=tú  [N]=PNJ")
    else:
        print(f"Turno {estado.turno + 1} de {TURNOS_TOTALES}   "
              f"(juega {'TÚ' if juego.quien_juega(estado) == 0 else 'el PNJ'})   "
              f"[P]=tú  [N]=PNJ")
    print("-" * 62)
    print(f"            {c[juego.MANGLAR]}")
    print(f"           /                    \\")
    print(f"  {c[juego.PUERTO]}                 {c[juego.ARRECIFE]} --- {c[juego.MAR_ABIERTO]}")
    print(f"           \\                    /")
    print(f"            {c[juego.BAHIA]}")
    print("-" * 62)
    print("Puntos por pez: " + ", ".join(
        f"{juego.NOMBRES[z]} {juego.PUNTOS_POR_PEZ[z]}" for z in range(1, 5)))
    for j, nombre in ((0, "Tú"), (1, "PNJ")):
        extra = f", carnadas {estado.carnadas[j]}" if juego.VARIANTE == "A" else ""
        red = "usada" if estado.redes_usadas[j] else "disponible"
        print(f"{nombre:4}: {estado.puntos[j]} puntos, en {juego.NOMBRES[estado.zonas[j]]}, "
              f"red {red}{extra}")
    print("=" * 62)


def describir_resultado(antes, despues, accion, jugador):
    """Cuenta qué pasó con el dado comparando el estado antes y después."""
    destino, metodo = accion
    capturados = antes.peces[destino] - despues.peces[destino]
    tormenta = destino != juego.PUERTO and despues.zonas[jugador] == juego.PUERTO
    if metodo is None:
        return f"Se mueve a {juego.NOMBRES[destino]} sin pescar."
    usado = {"anzuelo": "el anzuelo", "red": "la red", "carnada": "anzuelo con carnada"}[metodo]
    if capturados == 0:
        texto = f"Va a {juego.NOMBRES[destino]} con {usado}: no pesca nada."
    else:
        texto = (f"Va a {juego.NOMBRES[destino]} con {usado}: pesca {capturados} "
                 f"pez(es), +{capturados * juego.PUNTOS_POR_PEZ[destino]} puntos.")
    if tormenta:
        texto += " ¡TORMENTA! Vuelve al Puerto y pierde 1 punto."
    return texto


def mostrar_analisis(r):
    print("  Análisis del PNJ (valor > 0 favorece al PNJ, < 0 a la persona):")
    for a, v in sorted(r["valores"], key=lambda x: -x[1]):
        marca = "  <- elegida" if a == r["accion"] else ""
        print(f"    {nombre_accion(a):28} {v:+.4f}{marca}")
    print(f"  Nodos recorridos: {r['nodos']:,}   Tiempo: {r['tiempo']:.2f} s")


# ----------------------------------------------------------------------------
# Entradas
# ----------------------------------------------------------------------------
def leer(mensaje):
    try:
        return input(mensaje).strip()
    except EOFError:
        print("\nSin más entradas. Fin.")
        raise SystemExit(0)


def pedir_variante():
    print("Elige el juego:")
    opciones = ("base", "A", "B")
    for i, v in enumerate(opciones, 1):
        print(f"  {i}. {DESCRIPCION[v]}")
    while True:
        r = leer("Opción (1-3): ")
        if r in ("1", "2", "3"):
            return opciones[int(r) - 1]
        print("  Escribe 1, 2 o 3.")


def pedir_semilla():
    r = leer("Semilla del dado (Enter = aleatoria): ")
    if r == "":
        return random.randrange(10**6)
    try:
        return int(r)
    except ValueError:
        print("  No es un número; se usa una semilla aleatoria.")
        return random.randrange(10**6)


def pedir_accion(estado):
    acciones = juego.acciones_legales(estado)
    print("Tus acciones:")
    for i, a in enumerate(acciones, 1):
        print(f"  {i}. {nombre_accion(a)}")
    while True:
        r = leer(f"Elige (1-{len(acciones)}, 'q' para salir): ")
        if r.lower() == "q":
            raise SystemExit(0)
        if r.isdigit() and 1 <= int(r) <= len(acciones):
            return acciones[int(r) - 1]
        print("  Opción no válida.")


# ----------------------------------------------------------------------------
# Partida
# ----------------------------------------------------------------------------
def tirar_dado(estado, accion, rng):
    lista = juego.resultados(estado, accion)
    return rng.choices([s for p, s in lista], weights=[p for p, s in lista])[0]


def jugar(variante, semilla, analisis=True):
    ia.configurar_variante(variante)
    rng = random.Random(semilla)
    print(f"\n{DESCRIPCION[variante]}  |  semilla {semilla}")
    estado = juego.estado_inicial()

    while not juego.es_terminal(estado):
        mostrar_estado(estado)
        jugador = juego.quien_juega(estado)
        if jugador == 0:
            accion = pedir_accion(estado)
            print()
        else:
            print("Piensa el PNJ...")
            r = ia.elegir_accion(estado)
            accion = r["accion"]
            if analisis:
                mostrar_analisis(r)
            print(f"El PNJ elige: {nombre_accion(accion)}")
        nuevo = tirar_dado(estado, accion, rng)
        print(("Tú: " if jugador == 0 else "PNJ: ") + describir_resultado(estado, nuevo, accion, jugador))
        estado = nuevo

    mostrar_estado(estado)
    persona, pnj = estado.puntos
    print(f"FIN DE LA PARTIDA   Tú {persona} - {pnj} PNJ")
    u = juego.utilidad(estado)
    print("¡Ganaste!" if u < 0 else "Gana el PNJ." if u > 0 else "Empate.")


def main():
    ap = argparse.ArgumentParser(description="Pesca en el Pacífico: persona contra el PNJ minimax")
    ap.add_argument("--variante", choices=("base", "A", "B"), help="juego a jugar (si falta, se pregunta)")
    ap.add_argument("--semilla", type=int, help="semilla del dado (si falta, se pregunta)")
    ap.add_argument("--sin-analisis", action="store_true",
                    help="no mostrar el valor de cada acción del PNJ")
    args = ap.parse_args()

    variante = args.variante or pedir_variante()
    semilla = args.semilla if args.semilla is not None else pedir_semilla()
    while True:
        jugar(variante, semilla, analisis=not args.sin_analisis)
        if leer("\n¿Otra partida con el mismo juego? (s/n): ").lower() != "s":
            break
        semilla += 1   # misma secuencia reproducible, dado distinto


if __name__ == "__main__":
    main()
