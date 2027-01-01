# Centrevila · Marcha por tramo en Explora

**Actualización del 1 de enero de 2027.** El [Pont del Nin](Pont-web-B01.md) ya se cruza en Explora. La web completa [697 de 702 tramos](Cobertura-B01.md). Se conservan a continuación los ensayos de la versión anterior.

**27 de diciembre de 2026.** El controlador web completó 673 de 702 ejes sin colisiones en ambos sentidos. En otros 21 se encontró un desvío que une los mismos extremos. **Ocho tramos siguen sin conexión acreditada entre sus extremos**. Dos son peatonales, tres tienen acceso estimado y tres figuran como restringidos.

Esta simulación usa los datos locales de Explora y su controlador en Node. Quedan fuera el recorrido visual desde los lanzadores, las áreas sin eje, la entrada a cada edificio, la validación en calle y las vías ausentes del inventario de partida. Para la versión de escritorio, consultar [Escritorio B01](Escritorio-B01.md).

## Resultados por tramo

| Acceso del inventario | Total | Directo | Desvío | Aproximación | Sin alternativa local |
|---|---:|---:|---:|---:|---:|
| Peatonal | 369 | 348 | 19 | 2 | 0 |
| Estimado | 299 | 296 | 0 | 1 | 2 |
| Restringido | 34 | 29 | 2 | 1 | 2 |
| **Total** | **702** | **673** | **21** | **4** | **4** |

| Lote B01 | Total | Directo | Desvío | Aproximación | Sin alternativa local |
|---|---:|---:|---:|---:|---:|
| T1810 | 27 | 27 | 0 | 0 | 0 |
| T1909 | 27 | 27 | 0 | 0 | 0 |
| T1910 | 153 | 151 | 2 | 0 | 0 |
| T1911 | 15 | 15 | 0 | 0 | 0 |
| T1912 | 1 | 1 | 0 | 0 | 0 |
| T2008 | 4 | 4 | 0 | 0 | 0 |
| T2009 | 50 | 45 | 2 | 1 | 2 |
| T2010 | 163 | 154 | 7 | 2 | 0 |
| T2011 | 137 | 129 | 5 | 1 | 2 |
| T2012 | 16 | 15 | 1 | 0 | 0 |
| T2109 | 50 | 50 | 0 | 0 | 0 |
| T2110 | 51 | 47 | 4 | 0 | 0 |
| T2111 | 8 | 8 | 0 | 0 | 0 |

## Incidencias para revisar

- **Plaça dels Cotxes y Santa Eulàlia.** En T2010, los tramos 704378458-01 y 704378459-01 solo admiten una aproximación. Revisar la posición del extremo ocupado y el acceso peatonal.
- **Carrer de Sant Antoni.** En T2011, 151043682-02 admite una aproximación. La búsqueda local falla en 802728494-01 y 802728495-01. Las 76 muestras del primero están ocupadas. Contrastar el acceso y la geometría del encuentro.
- **Bulevar Diana.** En T2009, 699239568-01 y 699239568-02 quedan sin alternativa local. Las 1.030 muestras del segundo están ocupadas. El tramo 699239568-03 permite aproximarse. Revisar las condiciones de paso de la galería.
- **Ejes peatonales bloqueados en ambos sentidos con desvío.** Revisar Recreo (T2010, 692619585-02), Plaça de la Vila (T2010, 699193808-01 y 699193810-01), Sant Gervasi (T2011, 699040635-01) y Santa Eulàlia (T2110, 804685549-01). En la Vila el segundo desvío requirió ampliar la búsqueda de 4 a 6 m. Queda por contrastar el paso bajo porches.
- **Restricciones.** En 29 de los 34 tramos restringidos se puede caminar directamente en el juego. Hay que contrastar barreras, permisos y alternativas públicas. La rejilla solo informa de la posibilidad física de pasar en el modelo.

## Método y evidencia local

Desde la raíz, con los datos locales del atlas y de Explora, ejecutar `python trabajo/tramos_b01.py` tras generar el inventario viario y después `node trabajo/marcha_tramos_b01.mjs`. La prueba usa las líneas de `explora/pruebas/tramos-b01.json` derivadas de [OpenStreetMap](https://www.openstreetmap.org/copyright). En coordenadas locales suman 13.034,64 m, frente a los 13.031,25 m del inventario UTM por el cambio de escala de la transformación del atlas.

El [ensayo](../trabajo/marcha_tramos_b01.mjs) carga negocios y base de Explora, construye `Streets` y llama a `walk` hacia cada vértice, sin recolocar al jugador durante la marcha. Cada sentido empieza por separado en su extremo. El paso máximo es de 5 cm. La prueba registra una colisión si se acorta el paso y un bloqueo si el jugador queda inmóvil. Un deslizamiento permite llegar pese a la colisión.

Los archivos de evidencia se guardan en `explora/pruebas/`.

- `marcha-tramos-b01.csv` recoge 1.404 pruebas de eje. Hubo 1.348 recorridos directos, 30 con deslizamiento, 16 bloqueados y 10 con origen ocupado. De 511.999 pasos, 2.117 tuvieron colisión. Se caminaron 25.467,51 m, incluidos los intentos parciales. El mayor cambio de cota fue de 9,43 mm en T2012, 151043673-01, cerca de X −197,95 e Y 537,01. Hay otras 50 pruebas de alternativas, todas completadas sin colisiones.
- `perfiles-tramos-b01.csv` resume los dos sentidos y el perfil geométrico completo por eje, incluso tras un bloqueo. De 261.864 muestras separadas como máximo 5 cm, 4.599 estaban ocupadas. Todas las cotas interpoladas fueron finitas. Las cotas son relativas al modelo. Falta comprobar el suelo visible y las alturas reales.
- `alternativas-b01.json` conserva los vértices ensayados. La búsqueda usa una rejilla ortogonal de 25 cm con nodos en B01 hasta 4 m del eje y, si falla, hasta 6 m. Un desvío conserva ambos extremos. Una aproximación desplaza un extremo ocupado como máximo 2 m y como máximo la cuarta parte de la distancia recta entre extremos. Se valida cada alternativa con el mismo controlador en ambos sentidos. Una búsqueda fallida deja el caso abierto.

## Circuitos continuos en Chrome

**28 de diciembre de 2026.** Explora completó 1.326 recorridos dirigidos sobre 663 tramos, repartidos en 15 circuitos independientes. El mayor une **625 tramos en 12 lotes**. El lote T1912 solo aparece en el tercer circuito.

**31 de diciembre de 2026.** Se probaron [enlaces de ida y vuelta a los 14 circuitos secundarios](Enlaces-circuitos-B01.md). Quedan pendientes de validación los cruces de la Bomba y las zonas sin cobertura viaria.

| Circuito | Tramos | De acceso estimado | Marcha total (m) | Localización |
|---|---:|---:|---:|---|
| 1 | 625 | 281 | 23.684,53 | Todos los lotes salvo T1912 |
| 2 | 11 | 0 | 161,15 | T2010 y T2011, sin nombre de vía |
| 3 | 6 | 5 | 483,78 | Hospital, Ametller y Mas de l’Artís |
| 4 y 5 | 8 | 0 | 457,92 | Vapor y Recreo |
| 6 a 8 | 6 | 6 | 66,13 | Lleida, Josep Llanza y Soler i Carbonell |
| 9 a 15 | 7 | 4 | 172,13 | Josep Anton Marquès, Corralets, Mas de l’Artís, Santa Eulàlia y Sant Antoni |

Se excluyeron los 34 tramos restringidos y los cinco sin conexión completa de Cotxes y Sant Antoni. Se admitieron 644 ejes directos y 19 desvíos con los mismos extremos. La suma incluye 296 tramos de acceso estimado. Los bolardos se tratan como finales de ramal sin enlazar ambos lados. El [giro de Cotxes](Encuentros-B01.md) y otros enlaces especiales se verifican aparte.

El [generador](../app/proyecto/pruebas/circuitos-b01.mjs) agrupa extremos coincidentes y recorre cada tramo una vez por sentido, regresando por el mismo camino al terminar cada rama. En Chrome se conserva la posición del controlador entre tramos. Solo se inicializa al comienzo de cada circuito. Se comprueba cada empalme y el retorno al inicio con tolerancia de 0,00000001 m. Los quince circuitos cerraron sin colisiones ni deslizamientos. Se acumularon 25.025,63 m con un cambio máximo de cota de 9,43 mm por paso de hasta 5 cm.

Para repetir la prueba con las tablas locales, ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --circuitos`. El registro queda en `explora/pruebas/chrome-b01/circuitos.json`. Es una simulación del controlador compilado. No se renderizaron los quince circuitos completos ni se comprobaron sobre el terreno los permisos de paso.

## Recreo y Sant Gervasi en Chrome

El 29 de diciembre de 2026 se ejecutó `node app/proyecto/pruebas/marcha-chrome-b01.mjs --desvios` con el paquete de Explora instalado. Las 1.454 comparaciones coincidieron. Los ejes originales continúan bloqueados en ambos sentidos. El controlador pudo seguir las dos alternativas conservando los extremos del eje y regresar sin reiniciar la posición. En 273,825 m se registraron cero colisiones y un error de retorno de 0 m en ambos casos.

| Desvío | Longitud por sentido | Pasos por sentido | Mayor salto de cota | Fotogramas por sentido con W |
| --- | ---: | ---: | ---: | ---: |
| Recreo · T2010 · 692619585-02 | 75,185 m | 1.505 | 0,847 mm | 509 |
| Sant Gervasi · T2011 · 699040635-01 | 61,728 m | 1.236 | 1,911 mm | 419 |

Se renderizaron por separado las cuatro marchas con W simulada y giro automático. En Recreo, el rótulo al llegar fue Carrer del Vapor y al regresar Carrer del Recreo. En Sant Gervasi coincidió en ambos extremos. Las capturas y los registros `desvios.json` y `recorridos.json` se guardaron en `explora/pruebas/chrome-b01/`.

Con Shapely se comprobó que el polígono de B01 cubre ambas líneas completas de `alternativas-b01.json` y que ninguna intersecta los 34 ejes restringidos de `tramos-b01.json`. Esto no acredita la anchura libre ni los permisos reales. Los desvíos son trazados de ensayo y no se modificó la geometría del juego.

## Santa Eulàlia y el límite de Centrevila

El 29 de diciembre de 2026 se ensayó el tramo peatonal B01-T2110-804685549-01. Su eje de 47,330 m sigue bloqueado en ambos sentidos. El [contraste de perímetros](Red-B01.md#diferencias-de-perímetro) encontró el inicio del desvío a 0,422 mm fuera del anillo del atlas. Se ensayó un segundo trazado desplazando el origen 1 cm sobre el primer segmento. El resto de los vértices se conservó. La línea completa de esta variante queda al menos 8,78 mm dentro del anillo y 9,20 mm dentro de la unión de lotes. No intersecta ninguno de los 34 ejes restringidos identificados.

| Trazado de ensayo | Metros por sentido | Pasos por sentido | Fotogramas con W por sentido |
| --- | ---: | ---: | ---: |
| Desvío entre extremos originales | 61,823821 | 1.237 | 418 |
| Desvío con inicio interior | 61,813821 | 1.237 | 417 |

Con `node app/proyecto/pruebas/marcha-chrome-b01.mjs --santa`, las 1.454 comparaciones coincidieron. Las dos idas y vueltas continuas tuvieron cero colisiones, error de retorno cero y salto de cota máximo de 1,432 mm por paso. Las cuatro marchas renderizadas por separado con W simulada y giro automático terminaron en Carrer de Santa Eulàlia. Los registros `santa.json`, `recorridos.json` y las capturas quedan en local en `explora/pruebas/chrome-b01/`. La variante sirve para comprobar el perímetro y no reemplaza el origen cartográfico ni modifica el juego.
