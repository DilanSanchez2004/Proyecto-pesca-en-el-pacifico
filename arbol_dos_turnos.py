from fractions import Fraction
import juego as J

VARIANTE_ELEGIDA = "A"         # "base" o la variante elegida


def frac(p):
    return Fraction(p).limit_denominator(1000)


def valor_accion(estado, a):
    return sum(frac(p) * valor(s) for p, s in J.resultados(estado, a))


def valor(estado):
    """Valor esperado para el PNJ. El PNJ (jugador 1) maximiza y la persona (0) minimiza."""
    if J.es_terminal(estado):
        return Fraction(J.utilidad(estado))
    valores = [valor_accion(estado, a) for a in J.acciones_legales(estado)]
    return max(valores) if J.quien_juega(estado) == 1 else min(valores)


def mostrar(estado, nivel=0):
    pad = "    " * nivel
    if J.es_terminal(estado):
        print(f"{pad}HOJA  puntos(persona, PNJ)={estado.puntos}  utilidad={J.utilidad(estado)}")
        return
    quien = "MAX (PNJ)" if J.quien_juega(estado) == 1 else "MIN (persona)"
    print(f"{pad}[{quien}] turno {estado.turno}  puntos={estado.puntos}  valor={valor(estado)}")
    for a in J.acciones_legales(estado):
        destino, metodo = a
        print(f"{pad}  acción: ir a {J.NOMBRES[destino]}, {metodo or 'sin pescar'}"
              f"  -> valor esperado {valor_accion(estado, a)}")
        for p, s in J.resultados(estado, a):
            print(f"{pad}    azar p={frac(p)}  puntos={s.puntos}  peces={s.peces}  zonas={s.zonas}")
            mostrar(s, nivel + 3)


if __name__ == "__main__":
    J.configurar(VARIANTE_ELEGIDA)
    # Estado con 2 turnos por jugar: turno 4 (persona) y turno 5 (PNJ).
    # Persona en Mar abierto, PNJ en Puerto; empate 3-3; las dos redes ya se usaron;
    # solo el PNJ conserva su carnada (variante A). Quedan peces en Bahía (2) y Mar abierto (1).
    # Árbol de 18 hojas, valor de la raíz 19/36.
    e = J.Estado(
        turno=4,
        zonas=(J.MAR_ABIERTO, J.PUERTO),
        peces=(0, 0, 2, 0, 1),
        puntos=(3, 3),
        redes_usadas=(True, True),
        carnadas=(0, 1),
    )
    mostrar(e)
    print("\nValor del nodo raíz:", valor(e))