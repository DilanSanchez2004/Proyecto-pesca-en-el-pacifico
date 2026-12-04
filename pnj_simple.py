import random
import juego


def pnj_aleatorio(estado, rng):
    return rng.choice(juego.acciones_legales(estado))

def puntos_esperados(estado, accion):
    jugador = juego.quien_juega(estado)
    antes = estado.puntos[jugador]
    total = 0
    for p, s in juego.resultados(estado, accion):
        total += p * (s.puntos[jugador] - antes)
    return total

def pnj_voraz(estado, rng):
    acciones = juego.acciones_legales(estado)
    valores = [puntos_esperados(estado, a) for a in acciones]
    mejor = max(valores)
    candidatas = [a for a, v in zip(acciones, valores) if abs(v - mejor) < 1e-9]
    return rng.choice(candidatas)

if __name__ == "__main__":
    juego.configurar("base")
    rng = random.Random(1)
    e = juego.estado_inicial()
    for a in juego.acciones_legales(e):
        print(a, round(puntos_esperados(e, a), 3))
    print("voraz elige:", pnj_voraz(e, rng))
    print("aleatorio elige:", pnj_aleatorio(e, rng))