# Minimax con decisiones aleatorias

**Autores:** Santiago Andrey Morales Valencia — 2380753

## 1. Cómo decide el PNJ

El PNJ revisa **todas las formas en que puede terminar la partida**, desde el turno actual hasta el último, sin detenerse antes ni usar fórmulas para adivinar. Cada final vale $+1$ si gana el PNJ, $0$ si hay empate y $-1$ si gana la persona, y esos valores se suben por el árbol:

| Nodo | Quién decide | Valor |
|------|--------------|-------|
| **MAX** | El PNJ | El mayor de sus opciones |
| **MIN** | La persona | El menor de sus opciones |
| **AZAR** | El dado | Cada resultado $\times$ su probabilidad, sumados |

$$
V(s) =
\begin{cases}
\text{utilidad}(s) & \text{si la partida terminó} \\
\max_a \sum_r P(r)\, V(s') & \text{si juega el PNJ} \\
\min_a \sum_r P(r)\, V(s') & \text{si juega la persona}
\end{cases}
$$

## 2. Implementación (`minimax.py`)

- `valor(estado)`: devuelve la utilidad si la partida terminó; si no, el mayor valor de las acciones (MAX, PNJ) o el menor (MIN, persona).
- `valor_accion(estado, accion)`: el nodo AZAR; suma probabilidad $\times$ valor de cada resultado del dado.
- `agrupar(lista)`: junta los resultados del dado que dejan el mismo estado (por ejemplo, sacar 1 o 2 con la red da 0 peces).
- `nodos`: cuenta los nodos recorridos (MAX, MIN, AZAR y finales de partida).

Solo usa las funciones de `juego.py`, así que **el mismo código sirve para el juego base y las variantes A y B**. Las probabilidades son exactas: anzuelo en d6 (Manglar $\frac{5}{6}$, Bahía $\frac{4}{6}$, Arrecife $\frac{3}{6}$, Mar abierto $\frac{1}{6}$; 1 más con el rival en la zona y 1 menos con carnada), red en d4 (0 peces $\frac{2}{4}$, 1 pez $\frac{1}{4}$, 2 peces $\frac{1}{4}$) y tormenta en d4 ($\frac{1}{4}$).

## 3. Experimento 1: valor del estado inicial

Valores desde el punto de vista del PNJ: **a la persona le conviene el menor**.

| Primera acción de la persona | Base | A | B |
|------------------------------|:----:|:-:|:-:|
| **Bahía, anzuelo** | $\mathbf{-0.118}$ | $\mathbf{-0.106}$ | $\mathbf{-0.090}$ |
| Bahía, carnada | — | $-0.080$ | — |
| Bahía, red | $+0.008$ | $+0.022$ | $+0.022$ |
| Manglar, anzuelo | $+0.042$ | $+0.056$ | $+0.109$ |
| Manglar, red | $+0.237$ | $+0.248$ | $+0.284$ |
| Puerto | $+0.591$ | $+0.667$ | $+0.464$ |
| Nodos recorridos | 662 407 | 4 422 227 | 1 762 443 |

A la persona le conviene **ir a la Bahía con anzuelo** y guardar la red y la carnada. Tiene una **pequeña ventaja** ($V_0$ negativo y cercano a $0$), probablemente porque juega primero y llega antes a los peces.

## 4. Experimento 2: minimax contra minimax

**10 000 partidas** por juego con ambos jugadores usando minimax. El promedio de los resultados debe acercarse a $V_0$:

| Juego | $V_0$ | Promedio | Intervalo del 95 % |
|-------|:-----:|:--------:|:------------------:|
| Base | $-0.118$ | $-0.127$ | $[-0.147,\ -0.108]$ |
| A | $-0.106$ | $-0.116$ | $[-0.136,\ -0.097]$ |
| B | $-0.090$ | $-0.104$ | $[-0.123,\ -0.085]$ |

En los tres juegos **$V_0$ queda dentro del intervalo**, lo que confirma que el minimax calcula bien.

## 5. Árbol de los dos últimos turnos

Partida real del juego base (semilla 74). Al iniciar el turno 5: persona en la Bahía, PNJ en el Arrecife, **empate 2-2**, redes usadas. Peces: Manglar 3, Bahía 1, Arrecife 4, Mar abierto 1.

```
MIN (persona, turno 5)
 |-- Bahía, anzuelo     AZAR d6: 3 o más (2/3): va 4-2 --> MAX-A = 0
 |                               1 o 2   (1/3): va 2-2 --> MAX-B = 5/6
 |-- Puerto             sin dado: va 2-2              --> MAX-C = 5/6
 +-- Arrecife, anzuelo  AZAR d6: 5 o más (1/3): va 5-2 --> MAX-D = -2/3
                        (estorbo) 1 a 4 (2/3): va 2-2 --> MAX-E = 5/6

MAX-A (PNJ, turno 6, va perdiendo 4-2)
 |-- Arrecife, anzuelo     AZAR d6: 4 o más (1/2): gana 5-4 (+1)
 |                                  1 a 3   (1/2): pierde   (-1)  --> 0
 |-- Manglar, anzuelo      gane o no el pez, pierde        (-1)  --> -1
 |-- Bahía                 sin peces: pierde               (-1)  --> -1
 +-- Mar abierto, anzuelo  AZAR d6: solo 6 (1/6): +1 / (5/6): -1  --> -2/3
```

$$
V(\text{raíz}) = \min\left(\underbrace{\tfrac{2}{3}\cdot 0 + \tfrac{1}{3}\cdot\tfrac{5}{6}}_{\text{Bahía}=\frac{5}{18}},\ \underbrace{\tfrac{5}{6}}_{\text{Puerto}},\ \underbrace{\tfrac{1}{3}\cdot\left(-\tfrac{2}{3}\right) + \tfrac{2}{3}\cdot\tfrac{5}{6}}_{\text{Arrecife}=\frac{1}{3}}\right) = \tfrac{5}{18} \approx 0.278
$$

Es el mismo valor que calcula `minimax.valor`. En la partida, la persona fue a la Bahía y pescó (4-2). En MAX-A el PNJ eligió el **Arrecife**: el Manglar es casi seguro, pero 1 punto no le alcanza para ganar. Pescó y **ganó 5 a 4**. Con el marcador empatado (MAX-B, C y E) prefiere el Manglar, porque le basta 1 punto seguro. **Minimax no busca más puntos, sino más probabilidad de ganar.**
