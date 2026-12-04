import random
import juego
from pnj_simple import pnj_aleatorio, pnj_voraz


def jugar_partida(politica_persona, politica_pnj, rng):
    e = juego.estado_inicial()
    while not juego.es_terminal(e):
        if juego.quien_juega(e) == 0:
            accion = politica_persona(e, rng)
        else:
            accion = politica_pnj(e, rng)
        lista = juego.resultados(e, accion)
        e = rng.choices([s for p, s in lista],
                        weights=[p for p, s in lista])[0]
    return juego.utilidad(e)


if __name__ == "__main__":
    juego.configurar("base")
    rng = random.Random(42)
    resultados_partidas = [jugar_partida(pnj_aleatorio, pnj_voraz, rng)
                           for _ in range(1000)]
    print("victorias:", resultados_partidas.count(1))
    print("empates:  ", resultados_partidas.count(0))
    print("derrotas: ", resultados_partidas.count(-1))