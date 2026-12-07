"""Experimento 1: valor del estado inicial y de cada primera acción de la persona.

Se usa minimax puro, sin caché, para reportar el tamaño real del árbol.
Los valores son desde el punto de vista del PNJ: a la persona le conviene
la acción de MENOR valor. V0 < 0 significa ventaja para la persona.

Uso:  python experimento1.py [base|A ...]   (por defecto todas las de juego.VARIANTES_VALIDAS)
"""
import sys
import time

import juego
import minimax


def nombre_accion(accion):
    destino, metodo = accion
    return f"{juego.NOMBRES[destino]}" + (f", {metodo}" if metodo else " (sin pescar)")


def experimento(variante):
    juego.configurar(variante)
    estado = juego.estado_inicial()
    minimax.reiniciar_contador()
    inicio = time.time()

    # La raíz es un nodo MIN (empieza la persona): V0 = mínimo de sus acciones
    valores = {a: minimax.valor_accion(estado, a) for a in juego.acciones_legales(estado)}
    v0 = min(valores.values())

    t = time.time() - inicio
    nodos = minimax.nodos + 1  # +1 por la raíz

    print(f"\n=== Juego {variante} ===")
    print(f"{'Primera acción de la persona':32} {'Valor':>8}")
    for a, v in sorted(valores.items(), key=lambda x: x[1]):
        marca = "  <- mejor para la persona" if v == v0 else ""
        print(f"{nombre_accion(a):32} {v:+8.4f}{marca}")
    print(f"Valor del estado inicial V0 = {v0:+.4f}  ->  ventaja para "
          f"{'la persona' if v0 < 0 else 'el PNJ' if v0 > 0 else 'nadie'}")
    print(f"Nodos recorridos: {nodos:,}   Tiempo: {t:.1f} s")


if __name__ == "__main__":
    variantes = sys.argv[1:] or list(juego.VARIANTES_VALIDAS)
    for v in variantes:
        experimento(v)
