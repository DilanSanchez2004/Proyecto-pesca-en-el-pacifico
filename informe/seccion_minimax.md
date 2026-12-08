# Minimax con decisiones aleatorias

**Autores:** Santiago Andrey Morales Valencia — 2380753
Dilan Joseph Sanchez Silva — 2380492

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

## 2. Representación del estado

El informe usa el **juego base** y las **variantes A (carnada) y B (tormenta)**. Los tres comparten el mismo estado: la variante A usa el componente `carnadas` y la B solo cambia las transiciones, sin agregar componentes. Las tuplas de dos elementos se leen como (persona, PNJ).

| Componente | Tipo | Dominio | Significado |
|---|---|---|---|
| `turno` | entero | 0 a 6 | Turnos jugados. Par: juega la persona; impar: juega el PNJ |
| `zonas` | par | zonas 0 a 4 | Dónde está cada jugador |
| `peces` | 5 enteros | $\geq 0$ | Peces que quedan en cada zona |
| `puntos` | par | enteros $\geq 0$ | Puntos de cada jugador |
| `redes_usadas` | par | booleanos | Si cada jugador ya gastó su única red |
| `carnadas` | par | 0 o 1 | Carnadas que le quedan a cada jugador (siempre $(0,0)$ en el base y en B) |

Las zonas son Puerto (0), Manglar (1), Bahía (2), Arrecife (3) y Mar abierto (4), con 0, 1, 2, 3 y 4 puntos por pez. El estado es **inmutable y usa tuplas**, así que se puede usar como llave de un diccionario (agrupar resultados y guardar valores ya calculados).

- **Estado inicial:** `turno = 0`, ambos en el Puerto, `peces = (0, 3, 3, 4, 1)`, `puntos = (0, 0)`, redes sin usar y `carnadas = (0, 0)`, salvo en A, donde es $(1, 1)$.
- **Estado terminal:** `turno = 6` (tres turnos por jugador; la persona empieza). La utilidad es $+1$, $0$ o $-1$ según los puntos finales, siempre desde el punto de vista del PNJ.
- **Acciones:** una acción es (destino, método). El destino es una zona vecina o la propia. Si la zona no tiene peces, solo se puede mover sin pescar. Si tiene peces, se puede usar el anzuelo, la red (si no se usó) y, en A, la carnada (si queda una).
- **Transición:** cada acción produce una lista de pares (probabilidad, estado siguiente). El jugador se mueve, se restan los peces capturados, se suman sus puntos (peces $\times$ valor de la zona), se marca la red o la carnada usada y avanza el turno.

### Nodos de azar

Moverse sin pescar no tiene azar (probabilidad 1). El azar aparece solo al pescar. **Anzuelo y carnada** usan un d6: se pesca 1 pez si sale un valor mayor o igual al umbral, es decir, con probabilidad $(7-\text{umbral})/6$. El umbral de la zona sube 1 si el rival está en ella, y la carnada lo baja 1:

| Zona (puntos por pez) | Umbral | Anzuelo | Anzuelo con rival en la zona | Carnada | Carnada con rival |
|---|:-:|:-:|:-:|:-:|:-:|
| Manglar (1) | 2 | 5/6 | 4/6 | 6/6 (seguro) | 5/6 |
| Bahía (2) | 3 | 4/6 | 3/6 | 5/6 | 4/6 |
| Arrecife (3) | 4 | 3/6 | 2/6 | 4/6 | 3/6 |
| Mar abierto (4) | 6 | 1/6 | 0 (imposible) | 2/6 | 1/6 |

**Red** usa un d4 y captura $\max(0, \text{dado}-2)$ peces; con rival en la zona, un pez menos. Nunca se capturan más peces de los que quedan, y los resultados que dejan el mismo estado se agrupan.

| Situación | 0 peces | 1 pez | 2 peces |
|---|:-:|:-:|:-:|
| Sin rival en la zona | 1/2 | 1/4 | 1/4 |
| Con rival en la zona | 3/4 | 1/4 | 0 |

**Variante A (carnada).** Cada jugador empieza con una carnada. Solo se puede usar al pescar en una zona con peces, baja el umbral en 1 y se gasta aunque falle. Por eso `carnadas` forma parte del estado y el árbol crece de 662 407 a 4 422 227 nodos.

**Variante B (tormenta).** Cada vez que un jugador pesca (con anzuelo o red) en el Arrecife o en Mar abierto, después de resolver la captura hay una tormenta con probabilidad $\frac{1}{4}$ (y no hay tormenta con $\frac{3}{4}$). Con tormenta, el jugador **vuelve al Puerto y pierde 1 punto** (sin bajar de 0); los peces que ya capturó se quedan fuera del mar. Cada resultado de la pesca se divide así en dos (probabilidad $\times \frac{3}{4}$ y $\times \frac{1}{4}$), y el árbol pasa a 1 762 443 nodos.


## 3. Implementación (`minimax.py`)

- `valor(estado)`: devuelve la utilidad si la partida terminó; si no, el mayor valor de las acciones (MAX, PNJ) o el menor (MIN, persona).
- `valor_accion(estado, accion)`: el nodo AZAR; suma probabilidad $\times$ valor de cada resultado del dado.
- `agrupar(lista)`: junta los resultados del dado que dejan el mismo estado (por ejemplo, sacar 1 o 2 con la red da 0 peces).
- `nodos`: cuenta los nodos recorridos (MAX, MIN, AZAR y finales de partida).

Solo usa las funciones de `juego.py`, así que **el mismo código sirve para el juego base y las variantes A y B**. Las probabilidades son exactas: anzuelo en d6 (Manglar $\frac{5}{6}$, Bahía $\frac{4}{6}$, Arrecife $\frac{3}{6}$, Mar abierto $\frac{1}{6}$; 1 más con el rival en la zona y 1 menos con carnada), red en d4 (0 peces $\frac{2}{4}$, 1 pez $\frac{1}{4}$, 2 peces $\frac{1}{4}$) y tormenta en d4 ($\frac{1}{4}$).

## 4. Experimento 1: valor del estado inicial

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

## 5. Experimento 2: minimax contra minimax

**10 000 partidas** por juego con ambos jugadores usando minimax. El promedio de los resultados debe acercarse a $V_0$:

| Juego | $V_0$ | Promedio | Intervalo del 95 % |
|-------|:-----:|:--------:|:------------------:|
| Base | $-0.118$ | $-0.127$ | $[-0.147,\ -0.108]$ |
| A | $-0.106$ | $-0.116$ | $[-0.136,\ -0.097]$ |
| B | $-0.090$ | $-0.104$ | $[-0.123,\ -0.085]$ |

En los tres juegos **$V_0$ queda dentro del intervalo**, lo que confirma que el minimax calcula bien.

## 6. Experimento 3: PNJ simples contra personas simuladas

Se enfrentan tres PNJ (**minimax**, **voraz** y **aleatorio**) a dos personas simuladas (**aleatoria** y **voraz**), con **1 000 partidas por combinación** en cada juego (semilla base 2026, una semilla distinta por partida). El voraz elige la acción con más puntos esperados en ese turno, sin mirar al rival ni el futuro; el aleatorio elige al azar entre las acciones legales. Cada celda muestra la utilidad promedio del PNJ ($+1$ gana, $0$ empata, $-1$ pierde) y, entre paréntesis, las partidas ganadas por el PNJ, empatadas y ganadas por la persona. El error estándar de cada promedio está entre 0.024 y 0.031.

| PNJ | Persona | Base | Variante A | Variante B |
|---|---|:-:|:-:|:-:|
| minimax | aleatoria | $+0.517$ (730 / 57 / 213) | $+0.488$ (722 / 44 / 234) | $+0.518$ (724 / 70 / 206) |
| minimax | voraz | $+0.069$ (516 / 37 / 447) | $-0.069$ (460 / 11 / 529) | $+0.041$ (473 / 95 / 432) |
| voraz | aleatoria | $+0.409$ (657 / 95 / 248) | $+0.461$ (686 / 89 / 225) | $+0.422$ (660 / 102 / 238) |
| voraz | voraz | $-0.174$ (388 / 50 / 562) | $-0.402$ (265 / 68 / 667) | $-0.056$ (417 / 110 / 473) |
| aleatorio | aleatoria | $-0.034$ (416 / 134 / 450) | $-0.079$ (390 / 141 / 469) | $-0.042$ (401 / 156 / 443) |
| aleatorio | voraz | $-0.536$ (191 / 82 / 727) | $-0.586$ (161 / 92 / 747) | $-0.442$ (225 / 108 / 667) |

- **El orden es minimax, voraz, aleatorio** contra las dos personas y en los tres juegos. Hay dos diferencias pequeñas: minimax y voraz frente a la persona aleatoria en A ($+0.488$ y $+0.461$, dentro del error) y frente a la persona voraz en B ($+0.041$ y $-0.056$, diferencia más pequeña que en el base y en A).
- **La persona voraz es mucho más difícil que la aleatoria.** El PNJ aleatorio pasa de unos $-0.04$ a entre $-0.44$ y $-0.59$. Incluso el minimax queda cerca de 0 ($+0.069$, $-0.069$ y $+0.041$), porque la persona juega primero y $V_0 < 0$ en los tres juegos. Además, el minimax supone un rival óptimo y no aprovecha que el voraz juega peor; esta explicación es una hipótesis que no se verificó.
- **En A todos pescan más:** la persona voraz promedia entre 5.3 y 5.5 puntos, frente a 4.2 a 4.5 en el base, y los resultados de los PNJ contra ella empeoran.
- **En B los puntos bajan y los empates aumentan:** la persona voraz promedia unos 4.0 puntos y, por ejemplo, minimax contra voraz empata 95 veces frente a 37 en el base.
- Con un error estándar de unos 0.03, solo las diferencias mayores que 0.06 son significativas.

## 7. Árbol de los dos últimos turnos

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
