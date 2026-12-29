# Centrevila · Itinerarios entre la Vila y las llegadas de lote

**28 de diciembre de 2026.** Desde P01 (X −3, Y 9), el controlador de Explora completó la ida y el regreso a **diez de las trece llegadas** con el criterio ordinario. La llegada del Carrer de la Bomba se completó con un enlace final ampliado. T1912 y T2012 se resolvieron en el [ensayo por pavimento](Norte-B01.md). Las pruebas conservan las coordenadas exactas de las llegadas de Explora.

## Resultados en Node

| Lote | Llegada de Explora | Ida, m | Enlace final, m | Tramos estimados | Resultado |
| --- | --- | ---: | ---: | ---: | --- |
| T1810 | Plaça de Catalunya | 630,41 | 0,24 | 13 | Ida y vuelta |
| T1909 | Rambla de Salvador Samà | 506,01 | 0,25 | 9 | Ida y vuelta |
| T1910 | Carrer del Teatre | 498,46 | 0,005 | 6 | Ida y vuelta |
| T1911 | Carrer de la Bomba | 458,64 | 19,31 | 23 | Enlace ampliado |
| T1912 | Carrer de Sant Josep | — | — | — | Sin enlace probado |
| T2008 | Carrer de Josep Llanza | 418,76 | 3,05 | 2 | Ida y vuelta |
| T2009 | Rambla Principal | 213,08 | 1,42 | 2 | Ida y vuelta |
| T2010 | Carrer de la Mercè | 173,25 | 0,003 | 4 | Ida y vuelta |
| T2011 | Plaça de Pau Casals | 358,19 | 1,48 | 1 | Ida y vuelta |
| T2012 | Camí del Mas de l’Artís | — | — | — | Sin enlace probado |
| T2109 | Plaça de Soler i Gustems | 233,58 | 5,45 | 2 | Ida y vuelta |
| T2110 | Carrer de la Fruita | 75,37 | <0,001 | 0 | Ida y vuelta |
| T2111 | Carrer de Sant Pau | 303,87 | 0,07 | 12 | Ida y vuelta |

Los 22 trayectos sumaron **7.739,24 m y 155.054 pasos** sin choques. La posición llegó a cada destino y volvió a P01 sin recolocaciones entre ambos sentidos. Todos los componentes del movimiento pasaron el control de perímetro de B01. El mayor cambio de cota fue de **2,67 mm por paso**. Se acumularon 279,89 m con el paso terminado fuera de la capa viaria de Explora.

Los itinerarios usan total o parcialmente 141 tramos distintos. El inventario clasifica 58 como de acceso estimado. Diez de los once itinerarios atraviesan al menos uno. En T2008 y T2009 se utiliza el mismo desvío de la [prueba de marcha por tramo](Marcha-B01.md). Quedan pendientes el contraste en calle de los ejes estimados, de los enlaces dentro de la Vila y de los enlaces finales.

## Llegada ampliada y puntos pendientes

| Lote | Eje de la red ensayada desde P01 más próximo | Eje no restringido del inventario más próximo | Eje restringido más próximo |
| --- | --- | --- | --- |
| T1911 | 19,31 m · Plaça de Sant Antoni · 846504900-01 | 5,12 m · Carrer dels Corralets · 846504901-01 | 1,94 m · Carrer de la Bomba · 98110933-04 |
| T1912 | 100,26 m · 846504895-01, en T2011 | 15,89 m · Carrer de l’Hospital · 151043673-01, en T1912 | 72,88 m · 1132011953-01, en T2012 |
| T2012 | 69,19 m · 127740352-01, en T2011 | 1,06 m · Camí del Mas de l’Artís · 608124699-01 | 6,80 m · 1132011953-01 |

Las distancias de la tabla son rectas desde cada llegada hasta el eje. En T1911, el recorrido sale del eje de acceso estimado de la Plaça de Sant Antoni y camina 19,31 m hasta la llegada exacta del Carrer de la Bomba. El enlace se puede caminar en el modelo, pero el eje de la Bomba está etiquetado `access=destination`. Hay que comprobar el paso por la superficie utilizada y su conexión con la llegada antes de darla por resuelta.

En T1912, el tramo del Carrer de l’Hospital queda cerca de la llegada rotulada «Carrer de Sant Josep». En el inventario ese tramo tiene continuidad hasta el Camí del Mas de l’Artís, junto a la llegada de T2012. Los dos puntos de llegada son libres en la rejilla y la búsqueda no encuentra una conexión desde la Vila con los criterios del ensayo.

## Reproducción local

En la raíz del proyecto, ejecutar `node trabajo/lotes_b01.mjs` con los datos locales de Explora, el atlas y las pruebas de [red](Red-B01.md) y [marcha](Marcha-B01.md). Se reutiliza el controlador de [accesos](../trabajo/accesos_b01.mjs).

1. Se conectan por extremos compartidos los ejes directos y los desvíos con los mismos extremos, excluidos los ejes restringidos, las aproximaciones y los extremos con barreras inventariadas. Cada arista se recorre en ambos sentidos dentro del perímetro de B01. P01 se enlaza a los ejes de la Vila con rectas libres de hasta 15 m.
2. Desde cada llegada se prueban rectas hacia las proyecciones sobre los ejes conectados y hacia muestras del eje separadas como máximo 50 cm. El radio ordinario es de 15 m. Para T1911 se ensayó además un radio de 20 m. Se elige primero el enlace libre más corto de los ensayados y, en caso de empate, el itinerario más corto.
3. El controlador camina con pasos máximos de 5 cm. Al acabar la ida, invierte los vértices desde la posición alcanzada. Para cada componente horizontal del paso exige una celda libre dentro del perímetro. Se comprueban los choques, el regreso a P01, las distancias y las cotas finitas.

El archivo local `explora/pruebas/itinerarios-b01.json` guarda una fila por llegada. Para las rutas probadas, `xy` conserva la polilínea de ida, `ida` y `vuelta` guardan las métricas por sentido y `estimados` identifica los ejes de acceso pendiente. En las dos llegadas pendientes, `xy`, `ida` y `vuelta` quedan en `null`.

## Comprobación en Chrome

Con `node app/proyecto/pruebas/marcha-chrome-b01.mjs --lotes`, el controlador compilado de Explora completó las once idas y regresos sin reiniciar la posición entre sentidos. Los pasos, las distancias y el mayor salto por recorrido coincidieron con Node. Se repitió además T2110 en primera persona con W, dirección automática y reloj de simulación controlado. Fueron 75,371 m y 422 fotogramas por sentido. La interfaz indicó Carrer de la Fruita al llegar y Plaça de la Vila al volver.

Los resultados locales se guardan en `explora/pruebas/chrome-b01/itinerarios.json`. Las polilíneas se calcularon para esta prueba. La opción «Ruta a pie» de la aplicación calcula sus propios itinerarios.

## Rutas propuestas por Explora

Resultados históricos del paquete anterior. [Guía corregida en los 13 destinos desde la Vila](Guia-interior-B01.md). Para repetir las salidas con el paquete antiguo, usar la opción `--original` de `salidas-b01.mjs`.

El 28 de diciembre de 2026 se ejecutó el planificador de «Ruta a pie» desde la Vila hacia cada llegada. **Cinco propuestas salen del perímetro y siete presentan al menos un paso recortado por colisión** al seguir la línea en un sentido o en el otro. Ambos grupos se solapan. Las trece polilíneas se pudieron completar en la simulación, con correcciones de rumbo hacia el siguiente vértice. Solo T2011 y T2109 cumplieron a la vez los controles de perímetro, ausencia de recortes y llegada a la coordenada exacta. La prueba no verifica permisos.

| Lote | Longitud de la línea fuera de B01 (m) | Pasos recortados de ida / vuelta | Distancia final al punto (m) |
|---|---:|---:|---:|
| T1810 | 84,864 | 0 / 0 | 0 |
| T1909 | 125,123 | 0 / 0 | 0 |
| T1910 | 0 | 0 / 0 | 0,175 |
| T1911 | 0 | 1 / 2 | 0 |
| T1912 | 0 | 0 / 1 | 0 |
| T2008 | 100,355 | 0 / 3 | 0 |
| T2009 | 0 | 0 / 3 | 0 |
| T2010 | 0 | 0 / 1 | 0,170 |
| T2011 | 0 | 0 / 0 | 0 |
| T2012 | 45,747 | 2 / 2 | 0 |
| T2109 | 0 | 0 / 0 | 0 |
| T2110 | 0 | 0 / 0 | 0,233 |
| T2111 | 35,855 | 0 / 1 | 0 |

Ejecutar `node trabajo/guia_lotes_b01.mjs` y `node app/proyecto/pruebas/marcha-chrome-b01.mjs --guia`. El controlador compilado generó los mismos vértices que Node y coincidieron los pasos, recortes, distancias y máximos cambios de cota. Se invirtió la propuesta de ida desde la posición alcanzada. El juego puede recalcular al desviarse. Se ensayó la línea inicial, sin simular decisiones del usuario ni cambios de ruta. El [diagnóstico de los 16 recortes](Recortes-B01.md) distingue entre celdas que se saltan en el muestreo y colisiones en la posición intermedia del avance.

La longitud exterior se obtuvo con la diferencia geométrica de cada línea y el polígono del primer anillo B01 de `atlas.json`, transformado a coordenadas locales restando el origen y multiplicando por la matriz inversa. El campo `exterior` del registro local acumula en cambio los pasos terminados fuera. Los tres pequeños desfases de llegada corresponden al ajuste al nodo de la rejilla de 50 cm. La guía no exige pasar por ejes clasificados como peatonales. En T1912 la vuelta tiene un recorte y en T2012 la línea sale del barrio. El [control por pavimento](Norte-B01.md) verifica ambas llegadas por otros itinerarios.

## Salidas desde el lanzador web

Resultados históricos del paquete anterior. [Guía corregida en los 13 destinos desde la Vila](Guia-interior-B01.md). Para repetir las salidas con el paquete antiguo, usar la opción `--original` de `salidas-b01.mjs`.

El 28 de diciembre de 2026 se abrió `explora/Explorar.html` desde disco trece veces en Chrome 159.0.8154.113 a 1280 × 720, sin modificar scripts ni respuestas. En cada apertura se pulsó B, se eligió «Ruta a pie» para un lote distinto y se mantuvo W durante al menos dos segundos. En las trece salidas coincidieron el lote, el nombre y la distancia inicial con la propuesta calculada en Node, redondeada al metro superior. El indicador se redujo entre 2 y 5 m en todas las salidas. No se registraron errores de página ni solicitudes fallidas.

Se midieron 2.574 intervalos entre llamadas a `requestAnimationFrame` después de descartar los dos primeros por salida. La mediana fue de 10,0 ms, el percentil 95 de 10,1 ms y el máximo de 10,3 ms. Equipo con Ryzen 7 5800X y navegador sin ventana. Los intervalos describen la frecuencia de las llamadas del navegador durante el arranque de la marcha. No miden los fotogramas presentados por una pantalla física ni la fluidez de un recorrido completo.

Ejecutar `node app/proyecto/pruebas/salidas-b01.mjs` después de generar las propuestas de la guía. Las trece capturas y el registro de distancias, tiempos y versión del paquete quedan en `explora/pruebas/lanzadores/lotes/`. Entre ellas, T2012 pasó de 587 a 583 m y T1912 de 599 a 595 m. La comprobación de la trayectoria completa se registra aparte.
