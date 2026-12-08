# Pesca en el Pacífico

Juego de pesca por turnos entre una persona y el computador (PNJ). El PNJ decide con **minimax con decisiones aleatorias**: revisa todas las formas en que puede terminar la partida, teniendo en cuenta la suerte del dado, y escoge la jugada con más probabilidad de ganar.

Se puede jugar el **juego base**, la **variante A** (carnada) y la **variante B** (mal tiempo).

## Requisitos

Python 3.10 o superior. No se necesita instalar nada más.

## Jugar

```
python consola.py
```

Al empezar se escoge el juego y la semilla del dado. Con la misma semilla y las mismas jugadas se repite la partida.

También se puede escoger todo desde el inicio:

```
python consola.py --variante A --semilla 7
python consola.py --variante B --sin-analisis
```

`--sin-analisis` oculta el valor que el PNJ le da a cada jugada.

## Experimentos

| Comando | Qué hace |
|---|---|
| `python experimento1.py` | Valor del inicio de la partida y de cada primera jugada de la persona |
| `python experimento2.py` | 10 000 partidas de minimax contra minimax |
| `python experimento3.py` | PNJ minimax, voraz y al azar contra una persona al azar y una voraz (1 000 partidas cada uno) |
| `python experimento4.py` | Compara el juego base con las variantes A y B |

Todos corren en los tres juegos. El 2 y el 4 aceptan el número de partidas y la semilla, por ejemplo `python experimento2.py 1000 7`.

## Pruebas

```
python -m unittest test_minimax -v
```

## Archivos

| Archivo | Qué contiene |
|---|---|
| `juego.py` | Reglas del juego y de las variantes |
| `minimax.py` | El minimax |
| `ia.py` | Cómo elige el PNJ, cómo desempata y la memoria de estados ya calculados |
| `consola.py` | La partida en la terminal |
| `pnj_simple.py` | PNJ voraz y al azar |
| `experimento1.py` a `experimento4.py` | Los experimentos |
| `informe/` | El informe |
