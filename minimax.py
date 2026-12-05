"""Minimax con decisiones aleatorias (expectiminimax) para Pesca en el Pacífico.

Recorre el árbol completo hasta el final de la partida: sin corte por
profundidad y sin función de evaluación. El valor es desde el punto de
vista del PNJ: +1 gana el PNJ, -1 gana la persona, 0 empate.

Sirve igual para el juego base y las variantes: solo usa las funciones
de juego.py, que son las que cambian según la variante configurada.
"""
import juego

PERSONA, PNJ = 0, 1

# Nodos recorridos: MAX, MIN, AZAR y hojas (terminales) suman 1 cada uno.
nodos = 0


def reiniciar_contador():
    global nodos
    nodos = 0


def agrupar(lista):
    """Une los resultados del dado que dejan el mismo estado, sumando sus probabilidades."""
    grupos = {}
    for p, s in lista:
        grupos[s] = grupos.get(s, 0) + p  # Estado es inmutable -> sirve como llave
    return grupos


def valor_accion(estado, accion):
    """Valor esperado de una acción: nodo AZAR sobre los resultados del dado."""
    global nodos
    grupos = agrupar(juego.resultados(estado, accion))

    # Sin dado (p. ej. ir al puerto): un solo resultado, no hay nodo de azar
    if len(grupos) == 1:
        (s,) = grupos
        return valor(s)

    nodos += 1
    # AZAR: suma de P(r) * V(s')
    return sum(p * valor(s) for s, p in grupos.items())


def valor(estado):
    """V(s) del enunciado: utilidad, MAX (PNJ) o MIN (persona)."""
    global nodos
    nodos += 1

    if juego.es_terminal(estado):
        return juego.utilidad(estado)

    valores = [valor_accion(estado, a) for a in juego.acciones_legales(estado)]

    # MAX: el PNJ busca el mayor valor; MIN: la persona juega lo mejor posible
    if juego.quien_juega(estado) == PNJ:
        return max(valores)
    return min(valores)


# Nota: valor_accion llama a `valor` por su nombre en este módulo, así que
# la caché (ia.py) puede envolverla con `minimax.valor = con_cache(minimax.valor)`
# sin cambiar este código, y la recursión también pasará por la caché.
