# Minimax con decisiones aleatorias

**Autores:**

- Santiago Andrey Morales Valencia — 2380753
- Dilan Joseph Sanchez Silva — 2380492
- Valentina Betancourt Caicedo — 202459411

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

Partida real del juego base (semilla 1668). Al iniciar el turno 5: persona en la Bahía (sin peces), PNJ en el Arrecife, **empate 6-6**, redes usadas. Peces: Manglar 3, Bahía 0, Arrecife 2, Mar abierto 1.

![Árbol de los turnos 5 y 6, hecho a mano](arbol_a_mano.jpg)

El triángulo hacia abajo es la persona (MIN), los triángulos hacia arriba son el PNJ (MAX), los círculos son el dado (AZAR) y abajo está el marcador final con su utilidad. La línea roja es lo que pasó en la partida.

$$
V(\text{raíz}) = \min\left(\underbrace{\tfrac{1}{3}\cdot\left(-\tfrac{2}{3}\right) + \tfrac{2}{3}\cdot\tfrac{5}{6}}_{\text{Arrecife}=\frac{1}{3}},\ \underbrace{\tfrac{5}{6}}_{\text{Puerto}},\ \underbrace{\tfrac{5}{6}}_{\text{Bahía}}\right) = \tfrac{1}{3} \approx 0.333
$$

Es el mismo valor que calcula `minimax.valor`. En la partida, la persona fue al Puerto y el PNJ pescó con anzuelo en el Manglar ($\frac{5}{6}$): sacó 2 o más y **ganó 7 a 6**. Con el marcador empatado, el PNJ prefiere el Manglar, porque le basta 1 punto casi seguro. Si la persona hubiera pescado en el Arrecife y quedado 9-6, el PNJ ya no podría ganar con el Manglar y tendría que arriesgar. **Minimax no busca más puntos, sino más probabilidad de ganar.**

## 8. Experimento 4: cómo cambian las variantes el juego

Se jugaron **10 000 partidas** de minimax contra minimax en cada juego.

| | Base | A (carnada) | B (tormenta) |
|---|:-:|:-:|:-:|
| Valor inicial $V_0$ | $-0.118$ | $-0.106$ | $-0.090$ |
| Mejor primera jugada de la persona | Bahía, anzuelo | Bahía, anzuelo | Bahía, anzuelo |
| Gana la persona | 55.5 % | 54.5 % | 51.5 % |
| Empate | 1.1 % | 2.3 % | 6.9 % |
| Gana el PNJ | 43.4 % | 43.1 % | 41.6 % |
| Visitas al Arrecife por partida (persona / PNJ) | 1.22 / 1.56 | 1.11 / 1.60 | 1.32 / 0.87 |
| Visitas a Mar abierto por partida (persona / PNJ) | 0.19 / 0.21 | 0.51 / 0.19 | 0.07 / 0.12 |

- **La mejor primera jugada no cambia**, pero las variantes le quitan un poco de ventaja a la persona: $V_0$ se acerca a 0, sobre todo en B.
- **Variante A:** la carnada se usa en **todas las partidas**, casi siempre por los dos jugadores. Nadie la gasta en el primer turno: se guarda para el **Arrecife**, la zona que más vale. La persona la usa ahí en el turno 3 (71 % de las partidas) y el PNJ en el turno 4 (63 %). Además, con carnada la persona va casi tres veces más a Mar abierto en su último turno, porque su probabilidad de pescar sube de $\frac{1}{6}$ a $\frac{2}{6}$.
- **Variante B:** el PNJ **evita el Arrecife** (lo visita 0.87 veces por partida frente a 1.56 en el base) y Mar abierto se visita la mitad. Cada partida tiene en promedio 0.34 tormentas para la persona y 0.24 para el PNJ. Como la tormenta quita puntos, los **empates suben** de 1.1 % a 6.9 %.
- **Memoria de estados (caché):** el PNJ guarda el valor de las situaciones que ya calculó para no repetir cuentas. Las decisiones son idénticas con y sin ella, pero el trabajo baja mucho:

| Juego | Nodos sin caché | Nodos con caché | Tiempo sin / con |
|---|:-:|:-:|:-:|
| Base | 662 406 | 50 752 | 2.7 s / 0.5 s |
| A | 4 422 226 | 220 396 | 18.6 s / 2.4 s |
| B | 1 762 442 | 119 890 | 8.9 s / 1.6 s |

## 9. Conclusiones

1. **El minimax calcula bien.** En los tres juegos, el promedio de 10 000 partidas queda dentro del intervalo esperado alrededor de $V_0$, y los cálculos a mano (el ejemplo de la sección 4.1 del enunciado y el árbol de la sección 7) dan lo mismo que el código.
2. **La persona tiene una pequeña ventaja** en los tres juegos ($V_0 < 0$), porque juega primero y llega antes a los peces. Si los dos juegan perfecto, la persona gana cerca del 55 % de las partidas.
3. **La suerte pesa mucho.** Aun jugando perfecto, la persona pierde más de 4 de cada 10 partidas.
4. **El minimax es el mejor PNJ.** Le gana al voraz y al aleatorio en los tres juegos, y aprovecha los errores del rival: contra una persona que juega al azar gana unas 7 de cada 10 partidas.
5. **El minimax no busca más puntos, sino más probabilidad de ganar.** Con el marcador empatado prefiere un punto casi seguro, y cuando va perdiendo se arriesga en las zonas que más valen.
6. **Las variantes cambian la forma de jugar, pero no la primera jugada.** En A la carnada se guarda para el Arrecife; en B el PNJ evita las zonas con tormenta y hay más empates.
7. **La memoria de estados hace posible jugar sin esperas.** Da los mismos resultados con entre 13 y 20 veces menos trabajo.
