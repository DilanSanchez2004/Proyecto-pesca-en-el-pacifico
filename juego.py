from dataclasses import dataclass, replace
import random

NOMBRES = ("Puerto", "Manglar", "Bahía", "Arrecife", "Mar abierto")
PUERTO, MANGLAR, BAHIA, ARRECIFE, MAR_ABIERTO = 0, 1, 2, 3, 4
PUNTOS_POR_PEZ = (0, 1, 2, 3, 4)
PECES_INICIALES = (0, 3, 3, 4, 1)
UMBRAL_ANZUELO = (7, 2, 3, 4, 6)
VECINOS = ((0, 1, 2), (1, 0, 3), (2, 0, 3), (3, 1, 2, 4), (4, 3))

# "base" = juego base, "A" = carnada, "B" = mal tiempo
VARIANTES_VALIDAS = ("base", "A", "B")
VARIANTE = "base"   # valor por defecto si no se llama a configurar()

def configurar(variante):
    global VARIANTE
    if variante not in VARIANTES_VALIDAS:
        raise ValueError(f"Variante no disponible: {variante}. Use {VARIANTES_VALIDAS}.")
    VARIANTE = variante

@dataclass(frozen=True)
class Estado:
    turno: int
    zonas: tuple
    peces: tuple
    puntos: tuple
    redes_usadas: tuple
    carnadas: tuple = (0, 0)


def estado_inicial():
    return Estado(
        turno=0,
        zonas=(PUERTO, PUERTO),
        peces=PECES_INICIALES,
        puntos=(0, 0),
        redes_usadas=(False, False),
        carnadas=(1, 1) if VARIANTE == "A" else (0, 0),
    )


def quien_juega(estado):
    return estado.turno % 2


def es_terminal(estado):
    return estado.turno == 6


def utilidad(estado):
    puntos_persona, puntos_pnj = estado.puntos
    if puntos_pnj > puntos_persona:
        return 1
    if puntos_pnj < puntos_persona:
        return -1
    return 0

def acciones_legales(estado):
    jugador = quien_juega(estado)
    zona_actual = estado.zonas[jugador]
    acciones = []
    for destino in VECINOS[zona_actual]:
        if estado.peces[destino] == 0:
            acciones.append((destino, None))
        else:
            acciones.append((destino, "anzuelo"))
            if not estado.redes_usadas[jugador]:
                acciones.append((destino, "red"))
            if VARIANTE == "A" and estado.carnadas[jugador] > 0:
                acciones.append((destino, "carnada"))
    return acciones

def crear_estado(estado, destino, peces_capturados, usa_red, usa_carnada=False):
    jugador = quien_juega(estado)

    zonas = list(estado.zonas)
    zonas[jugador] = destino

    peces = list(estado.peces)
    peces[destino] -= peces_capturados

    puntos = list(estado.puntos)
    puntos[jugador] += peces_capturados * PUNTOS_POR_PEZ[destino]

    redes = list(estado.redes_usadas)
    if usa_red:
        redes[jugador] = True

    carnadas = list(estado.carnadas)
    if usa_carnada:
        carnadas[jugador] -= 1

    return Estado(estado.turno + 1, tuple(zonas), tuple(peces),
                  tuple(puntos), tuple(redes), tuple(carnadas))

def resultados(estado, accion):
    lista = resultados_base(estado, accion)
    destino, metodo = accion

    if VARIANTE != "B" or metodo is None or destino not in (ARRECIFE, MAR_ABIERTO):
        return lista

    jugador = quien_juega(estado)
    nueva = []
    for p, s in lista:
        nueva.append((p * 3 / 4, s))
        nueva.append((p / 4, aplicar_tormenta(s, jugador)))
    return nueva

def verificar(variante, partidas=2000):
    configurar(variante)
    for _ in range(partidas):
        e = estado_inicial()
        while not es_terminal(e):
            acciones = acciones_legales(e)
            assert acciones, "no hay acciones legales"
            for a in acciones:
                lista = resultados(e, a)
                assert abs(sum(p for p, s in lista) - 1) < 1e-9, "no suma 1"
            a = random.choice(acciones)
            lista = resultados(e, a)
            e = random.choices([s for p, s in lista],
                               weights=[p for p, s in lista])[0]
            assert min(e.peces) >= 0 and min(e.puntos) >= 0
    print(variante, "OK")

def resultados_base(estado, accion):
    destino, metodo = accion
    jugador = quien_juega(estado)
    estorbo = estado.zonas[1 - jugador] == destino

    # Sin pesca: un solo resultado, con probabilidad 1
    if metodo is None:
        return [(1.0, crear_estado(estado, destino, 0, False))]

    # Anzuelo: captura 1 pez o ninguno
    if metodo in ("anzuelo", "carnada"):
        usa_carnada = metodo == "carnada"
        umbral = UMBRAL_ANZUELO[destino]
        if estorbo:
            umbral += 1
        if usa_carnada:
            umbral -= 1
        p = max(0, 7 - umbral) / 6
        lista = []
        if p > 0:
            lista.append((p, crear_estado(estado, destino, 1, False, usa_carnada)))
        if p < 1:
            lista.append((1 - p, crear_estado(estado, destino, 0, False, usa_carnada)))
        return lista


    # Red: se lanza un d4 y se agrupan los resultados que dan lo mismo
    por_cantidad = {}
    for dado in (1, 2, 3, 4):
        peces = max(0, dado - 2)
        if estorbo:
            peces = max(0, peces - 1)
        peces = min(peces, estado.peces[destino])
        por_cantidad[peces] = por_cantidad.get(peces, 0) + 1 / 4
    return [(p, crear_estado(estado, destino, n, True))
            for n, p in por_cantidad.items()]

def aplicar_tormenta(estado, jugador):
    zonas = list(estado.zonas)
    zonas[jugador] = PUERTO

    puntos = list(estado.puntos)
    puntos[jugador] = max(0, puntos[jugador] - 1)

    return replace(estado, zonas=tuple(zonas), puntos=tuple(puntos))


if __name__ == "__main__":
    for v in VARIANTES_VALIDAS:
        verificar(v)
