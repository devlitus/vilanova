# Centrevila · Recortes en las rutas de «Ruta a pie»

**28 de diciembre de 2026.** La simulación reprodujo los **16 recortes de las siete propuestas** registradas por la guía de Explora. Una prueba de segmento que recorre los límites de celda y comprueba la banda del movimiento horizontal recalculó las 13 propuestas en memoria. Completaron la ida y la vuelta a siete tamaños de paso, con **182 trayectos sin recortes**. Cinco propuestas siguen saliendo del perímetro y tres conservan un pequeño desfase de llegada. [Rutas de la guía](Itinerarios-B01.md#rutas-propuestas-por-explora)

## Dónde se recorta la marcha

Las coordenadas X, Y se expresan en metros locales. Identifican la consulta de colisión rechazada por `walk`. Los segmentos se cuentan desde 1 en el sentido indicado.

| Llegada | Recortes de ida / vuelta | Segmentos y puntos ocupados |
| --- | ---: | --- |
| T1911 · Carrer de la Bomba | 1 / 2 | Ida 16 (−217,871, 254,882). Vuelta 3 (−217,867, 254,913) y 13 (−61,605, 56,629). |
| T1912 · Carrer de Sant Josep | 0 / 1 | Vuelta 12 (−95,121, 350,889). |
| T2008 · Carrer de Josep Llanza | 0 / 3 | Vuelta 12 (−20,884, −56,151) y 14 (−25,864, −28,399) y (−25,106, −27,636). |
| T2009 · Rambla Principal | 0 / 3 | Vuelta 6 (−20,884, −56,151) y 8 (−25,864, −28,399) y (−25,106, −27,636). Son los mismos puntos de T2008. |
| T2010 · Carrer de la Mercè | 0 / 1 | Vuelta 4 (−61,605, 56,629). Coincide con un recorte de T1911. |
| T2012 · Camí del Mas de l’Artís | 2 / 2 | Ida 17 (−98,875, 372,296) y (−98,875, 372,346). Vuelta 7 (−98,873, 372,364) y 9 (−95,121, 350,889). Este último coincide con T1912. |
| T2111 · Carrer de Sant Pau | 0 / 1 | Vuelta 7 (31,611, 95,146). |

## Causas y ensayo aislado

`Streets.clear` acepta rectas con muestras separadas hasta 8,33 cm. A esa separación puede saltarse una esquina de una celda ocupada. En T1911 y T2012 la recta entra en una celda ocupada durante **2,69 y 3,58 cm**, respectivamente. También quedan sin muestrear contactos puntuales con esquinas. Al comprobar los bordes de celda y los intervalos intermedios se eliminan nueve recortes a 5 cm, repartidos entre T1911, T1912, T2010 y T2012.

Los siete recortes restantes, en T2008, T2009 y T2111, tienen la recta libre. `walk` cambia X y luego Y, y la posición intermedia intenta entrar en una celda vecina ocupada. Probar todos los segmentos de la propuesta con el propio controlador, en los dos sentidos y a 5 y 8 cm, elimina los recortes en esos tamaños. La variante que comprueba la banda completa considera todo movimiento intermedio de hasta 8 cm por subpaso. En cada fila basta revisar los dos extremos de la banda, truncados en los extremos del segmento. Su ancho máximo de 16 cm es menor que el lado de la celda más pequeña, de 25 cm.

| Prueba de segmento en memoria | Propuestas con recortes a 5 / 8 cm | Recortes de ida y vuelta a 5 / 8 cm |
| --- | ---: | ---: |
| Muestreo original | 7 / 12 | 16 / 28 |
| Bordes de celda e intervalos | 3 / 12 | 7 / 22 |
| Celdas y el controlador a 5 y 8 cm | 0 / 0 | 0 / 0 |
| Celdas y banda de avance horizontal | 0 / 0 | 0 / 0 |

Con la banda se revisó cada segmento devuelto por el planificador y se repitió la marcha a 3,1, 4,6, 5,0, 5,9, 6,7, 7,9 y 8,0 cm. Las cinco propuestas con pasos exteriores siguen siendo T1810, T1909, T2008, T2012 y T2111. Por ejemplo, la ida a T2012 acaba pasos a lo largo de 46,34 m fuera de B01 frente a 45,72 m en la propuesta original medida por el mismo método. Los desfases de llegada de T1910, T2010 y T2110 siguen siendo 0,175, 0,170 y 0,233 m. El ensayo comprueba colisiones sobre la propuesta original o recalculada. El perímetro, el ajuste a la coordenada exacta y los permisos de itinerario requieren controles propios.

## Reproducir

Ejecutar `node trabajo/recortes_b01.mjs` desde la raíz con los datos locales de Explora y `explora/pruebas/guia-lotes-b01.json`, generado por el [ensayo de la guía](Itinerarios-B01.md#rutas-propuestas-por-explora). El [script](../trabajo/recortes_b01.mjs) coteja los vértices, pasos, recortes y distancias originales antes de cambiar `clear` en la instancia de prueba. `explora/pruebas/recortes-b01.json` guarda cada recorte, las coordenadas probadas, los intervalos ocupados, las nuevas polilíneas y los resultados por sentido. La prueba se ejecutó en Node.
