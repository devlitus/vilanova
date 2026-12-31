# Centrevila · Aproximaciones al patrimonio desde la Vila

## Revisión del Foment

**31 de diciembre de 2026.** La [corrección de A-74](Patrimonio-B01.md#cols-1-y-santa-madrona-1) añade una aproximación desde la Vila hasta Santa Madrona 1. Se mantuvieron los destinos de las 48 fincas anteriores. Solo cambia el último giro de A-18. En el ensayo revisado, Chrome y Node completaron 98 trayectos sobre 49 fincas sin colisiones. En 44 se alcanzó un frente candidato y en cinco solo el entorno.

El Foment sumó 289,352 m por sentido y 11.596 pasos de simulación en total. El último eje fue Santa Madrona. El destino queda a 1,50 m de la fachada modular y a 1,76 m de la [entrada cartografiada](https://www.openstreetmap.org/node/4295458515). Hay nueve ejes de acceso estimado. El ensayo no demuestra que se pueda entrar al edificio. La prueba independiente del paso directo de Sant Antoni continúa fallando en ambos sentidos.

Para reproducir el contraste con los datos locales ya preparados, ejecutar en orden desde la raíz. Los archivos revisados se guardan por separado.

```powershell
python trabajo/patrimonio_b01.py
node trabajo/accesos_b01.mjs --revisado
python trabajo/portales_b01.py --revisado
python trabajo/limites_patrimonio_b01.py
node app/proyecto/pruebas/marcha-chrome-b01.mjs --patrimonio --revisado
```

## Último giro de Can Font

**31 de diciembre de 2026.** La aproximación revisada a Llarga 1 evita el extremo de la línea de calle que sobresalía del barrio. Desde el vértice anterior se camina hasta la misma posición frente a la fachada. El nuevo enlace solo se acepta si está libre en ambos sentidos. La dirección del portal se mantiene en T2111 y la finca en T2011.

El [control geométrico](../trabajo/limites_patrimonio_b01.py) mide 3,46 mm de línea fuera del perímetro por sentido en la ruta anterior. Los 2,44 cm del ensayo histórico corresponden a pasos completos que terminaban fuera, sumando ida y vuelta. El nuevo trazado mide 391,636 m por sentido y deja un margen mínimo de 26,57 cm entre la línea y el límite de B01. Es un margen cartográfico, sin implicaciones sobre el ancho de paso.

En las 49 fincas, las 98 líneas completas están dentro de B01. Node y Chrome coinciden en los 523.700 pasos y 26.136,29 m acumulados sin colisiones. En el conjunto de rutas aún se cuentan 318,66 m de pasos con final fuera de la capa viaria, incluidos 7,92 m de ida y 7,87 m de vuelta en A-18. El límite administrativo y la superficie de paso son controles distintos. La corrección afecta al ensayo patrimonial local y no modifica el juego distribuido.

## Ensayo histórico

**27 de diciembre de 2026.** El controlador de Explora completó 48 recorridos de ida y vuelta desde la Plaça de la Vila. En 43 fincas se llegó a 1,50 m de un módulo de fachada. En las otras cinco solo se alcanzó el entorno. **Ninguna de estas pruebas acredita la ubicación de una puerta, el permiso de paso ni un umbral practicable.**

La selección de [patrimonio](Patrimonio-B01.md) contiene 75 consultas de dirección. Se conservaron las 18 sin coincidencia exacta y las ocho que solo coinciden fuera de B01, sin asignarles rutas. Las 49 coincidencias de 46 fichas dan 48 fincas. A-19 y A-74 comparten el número 1 de la Plaça de les Cols y la misma referencia. La revisión anterior corrige esa coincidencia.

## Resultados por lote de la finca

| Lote | Fincas ensayadas | A 1,50 m de un módulo | Solo entorno | Rutas con algún tramo de acceso estimado |
|---|---:|---:|---:|---:|
| T1910 | 2 | 2 | 0 | 2 |
| T2009 | 7 | 7 | 0 | 7 |
| T2010 | 19 | 16 | 3 | 13 |
| T2011 | 17 | 16 | 1 | 12 |
| T2110 | 2 | 2 | 0 | 2 |
| T2111 | 1 | 0 | 1 | 1 |
| **Total** | **48** | **43** | **5** | **37** |

Los otros siete lotes carecen de fincas candidatas en esta selección. Se usó el lote de `atlas/datos/edificios.csv`, que coincide con los módulos de fachada. Dos direcciones caen en otra tesela. En A-18 la dirección está en T2111 y la finca en T2011. En A-52 la dirección está en T2010 y la finca en T2110.

De las 43 llegadas próximas, 38 usan como último eje una vía del mismo nombre que la dirección. En cinco casos hay que verificar desde qué calle se entra. A-49 se aproxima desde Sant Gervasi, A-52 desde Santa Eulàlia, A-53 y A-54 desde Caputxins y A-73 desde Sant Joan. En A-69 el destino dista 20,6 m del punto de dirección pese a la proximidad del módulo.

| Ficha | Dirección | Qué falta comprobar en las cinco llegadas al entorno |
|---|---|---|
| A-47 | Sant Josep 14 | El eje conectado termina a 33,61 m del módulo más cercano. Revisar la continuidad del eje y el límite del barrio. |
| A-51 | Vila 12 | Casa Olivella conserva una pieza singular sin módulo. El destino queda a 5,49 m de la coordenada del atlas. Localizar la entrada. |
| A-65 | Sant Joan 37 | El punto queda a 4,01 m del módulo más próximo y 21,1 m de la dirección. Revisar la esquina. |
| A-68 | Vila 7 | Los dos módulos dan a la cara opuesta. El más próximo queda a 26,69 m. Contrastar el frente de la plaza y los porches. |
| A-72 | Pàdua 14 | Se llega desde Sant Pau a 12,65 m del módulo. Revisar la continuidad de Pàdua. |

## Marcha y límites

Se caminaron **25.557,80 m en 512.110 pasos** entre los 96 trayectos, sin colisiones ni bloqueos. El mayor salto de cota del modelo fue de 3,97 mm por paso. La suma incluye tramos repetidos. Los recorridos utilizan total o parcialmente 137 identificadores de la [red](Red-B01.md), 81 de acceso estimado. Se excluyeron los ejes restringidos y los incidentes en bolardos identificados. El permiso de los enlaces libres dentro de las plazas y al final de cada recorrido sigue pendiente.

Se acumularon 317,94 m con el paso terminado fuera de la capa viaria. Diez rutas superan 0,50 m en un sentido o en ambos. Son A-18, A-21, A-36 a A-41, A-68 y A-80. En A-68 se cuentan 39,75 m por sentido. El dato señala dónde revisar el pavimento y los porches. A-21 y A-22 usan parte de la aproximación occidental de [Sant Antoni](Encuentros-B01.md) sin atravesar el Pont del Nin. En A-18 un vértice de Plaça Llarga queda 0,39 mm fuera del perímetro transformado del atlas. Los dos pasos que acaban allí suman 2,44 cm. Se conserva la discrepancia de borde en el registro.

## Reproducción local

Con los datos locales de Explora y el atlas, ejecutar `python trabajo/patrimonio_b01.py`, generar los [tramos y perfiles de marcha](Marcha-B01.md) y ejecutar `node trabajo/accesos_b01.mjs`. El [ensayo](../trabajo/accesos_b01.mjs) utiliza la red derivada de [OpenStreetMap](https://www.openstreetmap.org/copyright), las fachadas y el controlador web en Node. No modifica la versión distribuida.

1. Se conectan los extremos de los ejes transitables y las alternativas ensayadas. Desde P01 (X −3, Y 9) se prueban enlaces libres de hasta 15 m a los ejes de la plaza. Se calcula la ruta más corta en ese grafo hasta cada nodo alcanzable.
2. Se proyecta el punto de dirección sobre el módulo más próximo de la misma referencia y se busca un destino a 1,50 m hacia el exterior. En Vila 7 y Vila 12 se usa la dirección solo para buscar un eje próximo. Los módulos disponibles no sirven para determinar el frente de la plaza.
3. Se examinan ejes conectados en un radio de 95 m. Se admite un enlace final recto de hasta 15 m si el controlador lo recorre en ambos sentidos sin colisiones. Se minimiza la distancia restante al objetivo, añadiendo un metro si la vía difiere y el 2 % de la separación entre el eje y el objetivo. Desempata la longitud del recorrido. La prueba de proximidad admite 1 cm de tolerancia y exige estar del lado exterior del módulo.
4. Se cargan los obstáculos, las terrazas y el relieve de Explora. Se aplica `walk` en pasos máximos de 5 cm sobre `Streets`. El regreso invierte los vértices desde la posición alcanzada sin recolocar al jugador. La prueba verifica celdas libres y alturas finitas. Las distancias fuera de vía y de B01 se acumulan según el punto final de cada paso.

En `explora/pruebas/`, `accesos-b01.csv` conserva las 75 consultas, los lotes de finca y dirección, las distancias, el último eje y la marcha. El ordinal de frente sigue el orden de `fachadas/Frentes.csv` dentro de cada referencia. `accesos-b01.json` conserva por finca los vértices de ida y vuelta, los ejes, las alternativas y las métricas por sentido. Las coordenadas de las direcciones y los módulos interpretativos sirven para elegir puntos de observación. Queda pendiente el contraste visual y documental de los accesos reales.

## Repetición en Chrome

Al ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --patrimonio` el controlador del juego compilado reprodujo los 96 trayectos sin choques. Coincidieron con Node los pasos, las colisiones, las distancias y el salto máximo por trayecto. Cada sentido se inició por separado.

Se renderizaron además dos idas y sus regresos en primera persona con W, giro automático y tiempo de simulación controlado. A-51 recorrió 44,61 m por sentido y A-54 recorrió 48,46 m. Ambos regresos terminaron en (−3, 9). Las capturas locales de llegada en `explora/pruebas/chrome-b01/` muestran una calle en perspectiva en A-51 y un escaparate muy próximo en A-54. Ninguna permite identificar por sí sola el inmueble completo.

## Vistas a pie de calle

Con `--patrimonio --vistas` el mismo ensayo genera `vistas.json` y 47 capturas locales numeradas por el orden de las 48 fincas. A-51 carece de módulo y se omite. La cámara se sitúa en una posición libre de los primeros 12 m del regreso y mira al punto del módulo más cercano a la llegada. El criterio de selección minimiza la diferencia con una distancia de 6 m. Esta prueba coloca la cámara por separado y no comprueba la línea de visión.

En 44 vistas la distancia al punto elegido quedó a menos de 5,1 cm de los 6 m. En A-47 quedó a 33,6 m, en A-68 a 26,4 m y en A-72 a 12,6 m. La inspección de las imágenes revela tres problemas concretos para el contraste de los exteriores.

- A-68 (40) muestra una superficie lisa que ocupa el campo de visión. A-47 (26) muestra una pared sin huecos a la derecha de la calle. En A-72 (43) domina un escaparate próximo.
- En A-23 (08) un escaparate azul tapa casi toda la perspectiva aunque la distancia al objetivo sea de 6 m.
- En las vistas 16 y 18 se repite el esquema de portal central y dos toldos a rayas. En la 46 se lee «Círcol Catòlic». Los rótulos y patrones visibles sirven para localizar qué revisar frente a fotografías fechadas por finca.

Estos resultados describen la representación en Explora. Siguen pendientes la identificación de los inmuebles y el contraste de puertas, plantas altas y anchuras reales.
