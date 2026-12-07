"""Decisión del PNJ (Persona 3): elegir_accion, desempate y caché.

- elegir_accion(estado) llama a minimax.valor_accion para cada acción legal
  y devuelve el valor de cada una, la elegida, los nodos recorridos y el tiempo.
- La caché envuelve a minimax.valor SIN modificar minimax.py:
      minimax.valor = con_cache(minimax.valor)
  Como valor_accion llama a `valor` por su nombre en el módulo minimax, la
  recursión completa pasa por la caché.
- La caché se reinicia al cambiar de variante (configurar_variante): un estado
  del juego base y uno de la variante B son iguales como llave, pero valen distinto.

REGLA DE DESEMPATE (acciones con el mismo valor minimax, tolerancia 1e-9):
  1. Se prefiere la acción con más puntos esperados en ese mismo turno
     (la misma cuenta del PNJ voraz). Si el resultado final es igual, conviene
     el camino que ya deja más puntos asegurados.
  2. Si aún hay empate, se toma la primera en el orden de juego.acciones_legales
     (vecinos en orden de VECINOS; anzuelo, red y carnada en ese orden).
  La regla es determinista: el mismo estado siempre da la misma acción.
"""
import time

import juego
import minimax
from pnj_simple import puntos_esperados

EPS = 1e-9

# valor sin envolver: se guarda al importar para no apilar cachés al reiniciar
_valor_puro = minimax.valor


class ConCache:
    """Envuelve una función de estado -> número y recuerda lo ya calculado."""

    def __init__(self, funcion):
        self.funcion = funcion
        self.memo = {}          # Estado es inmutable -> sirve como llave
        self.aciertos = 0
        self.fallos = 0

    def __call__(self, estado):
        if estado in self.memo:
            self.aciertos += 1
            return self.memo[estado]
        self.fallos += 1
        v = self.memo[estado] = self.funcion(estado)
        return v

    def __len__(self):
        return len(self.memo)


def con_cache(funcion):
    return ConCache(funcion)


def activar_cache():
    """Instala una caché NUEVA y vacía sobre minimax.valor."""
    minimax.valor = con_cache(_valor_puro)


def desactivar_cache():
    """Vuelve al minimax puro (sin caché)."""
    minimax.valor = _valor_puro


def cache_activa():
    return isinstance(minimax.valor, ConCache)


def reiniciar_cache():
    """Vacía la caché (si estaba activa) y pone el contador de nodos en cero."""
    if cache_activa():
        activar_cache()
    minimax.reiniciar_contador()


def configurar_variante(variante, usar_cache=True):
    """Cambia de juego y reinicia la caché para no mezclar valores entre variantes."""
    juego.configurar(variante)
    desactivar_cache()
    if usar_cache:
        activar_cache()
    minimax.reiniciar_contador()


def elegir_accion(estado):
    """Evalúa cada acción legal con minimax y escoge la mejor para quien juega.

    Quien juega es el PNJ (nodo MAX: mayor valor) o la persona (nodo MIN:
    menor valor); así sirve también para el minimax-contra-minimax.

    Devuelve un diccionario:
      accion  : la acción elegida
      valores : lista [(accion, valor), ...] en el orden de acciones_legales
      nodos   : nodos recorridos en esta decisión (con caché, solo los nuevos)
      tiempo  : segundos que tardó
    """
    acciones = juego.acciones_legales(estado)
    maximiza = juego.quien_juega(estado) == minimax.PNJ

    nodos_antes = minimax.nodos
    inicio = time.perf_counter()
    valores = [minimax.valor_accion(estado, a) for a in acciones]
    tiempo = time.perf_counter() - inicio
    nodos = minimax.nodos - nodos_antes

    mejor = max(valores) if maximiza else min(valores)
    empatadas = [i for i, v in enumerate(valores) if abs(v - mejor) < EPS]
    # Desempate: más puntos esperados en el turno; luego el orden de acciones_legales
    elegida = max(empatadas,
                  key=lambda i: (round(puntos_esperados(estado, acciones[i]), 9), -i))

    return {
        "accion": acciones[elegida],
        "valores": list(zip(acciones, valores)),
        "nodos": nodos,
        "tiempo": tiempo,
    }


if __name__ == "__main__":
    for v in ("base", "A", "B"):
        configurar_variante(v)
        r = elegir_accion(juego.estado_inicial())
        print(f"{v}: elige {r['accion']}  nodos={r['nodos']:,}  "
              f"tiempo={r['tiempo']:.2f} s  estados en caché={len(minimax.valor):,}")
