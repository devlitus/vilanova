# Centrevila · Conexión por pavimento con T1912 y T2012

**28 de diciembre de 2026.** El controlador de Explora completó la ida y el regreso desde la Plaça de la Vila a las dos llegadas septentrionales que quedaron abiertas en el [ensayo por ejes](Itinerarios-B01.md). La búsqueda por la rejilla encontró paso sobre el pavimento de B01 junto al Carrer de Sant Josep, donde el eje dibujado en Explora queda fuera del perímetro y el lateral caminable queda dentro.

| Llegada | Metros por sentido | Pasos por sentido | Sin pavimento, ida / vuelta, m | Cerca de eje estimado, ida, m | Sin eje de B01 atribuido, ida, m | Eje restringido más cercano, m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T1912 · Carrer de Sant Josep | 777,50 | 15.550 | 0,60 / 0,65 | 166,40 | 125,70 | 65,76 |
| T2012 · Camí del Mas de l’Artís | 824,00 | 16.480 | 0,60 / 0,65 | 258,00 | 57,10 | 5,62 |

Las cuatro marchas sumaron **3.203 m y 64.060 pasos**, sin choques ni salida de B01. Se partió del punto P01 (X −3, Y 9), se alcanzaron las coordenadas exactas de cada llegada y se volvió desde esa posición sin recolocar al jugador. El único hueco de la capa de pavimento aparece en P01, hasta aproximadamente Y 9,6. La rejilla permite caminar sobre ese fragmento. Los mayores cambios de cota fueron 3,24 mm por paso en T1912 y 9,49 mm en T2012. Este último se registró junto al Carrer de l’Ametller cerca de X −159,25, Y 482,1.

## Continuidad en el límite norte

- **Paso común junto al Carrer de Sant Josep.** Cada ida recorre un intervalo de unos 51–52 m de pavimento de B01 sin un eje del inventario recortado a 3 m o menos. La línea del Carrer de Sant Josep en los datos de Explora queda al otro lado del perímetro. En T1912, desde (−194, 426,75), la proyección sobre esa línea queda a 2,15 m y fuera de B01. En T2012 se comprueba lo mismo desde (−194, 427), a 2,30 m.
- **Llegada T1912.** Tras pasar junto a l’Ametller, los últimos 70,00 m carecen de eje de B01 atribuido y conservan la marca de pavimento. En la llegada (−239,5, 485,5), la proyección sobre el Carrer de Sant Josep dibujado en Explora queda a 2,41 m y fuera de B01.
- **Llegada T2012.** Tras el paso común, el itinerario gira hacia l’Ametller y alcanza el tramo peatonal del Camí del Mas de l’Artís. El tramo restringido más cercano, 1132011953-01, queda a 5,62 m de la polilínea recorrida. Para T1912, el tramo restringido más cercano es 1134243560-01, a 65,76 m.

Los metros de acceso estimado se atribuyen por proximidad al eje no restringido más cercano del inventario de B01. En ambas idas destacan 60,45 m asociados a 98215642-03, en el Carrer Major, y más de 43 m a 98215631-02, en el Carrer de Sant Josep. En T2012 se añaden 55,10 m asociados a 281908693-02 y 42,80 m a 281908693-01, ambos en l’Ametller. Quedan por contrastar el paso real por el lateral de Sant Josep, los accesos estimados y la superficie junto a los cambios de cota.

## Repetición local

Desde la raíz, ejecutar `node trabajo/norte_b01.mjs` con los datos de Explora, del atlas y del [inventario de ejes](Red-B01.md). El [ensayo](../trabajo/norte_b01.mjs) usa una rejilla ortogonal de 25 cm y exige que cada centro y cada punto medio estén libres y dentro de B01. Se excluye una franja de 2 m a cada lado de los ejes restringidos del inventario. Se comprueba también la distancia geométrica mínima de la polilínea a esos ejes. Este margen es un criterio de búsqueda y no representa el ancho observado de una vía.

La búsqueda pondera cada tramo de rejilla por un factor 1 en pavimento y 12 fuera de él, promediado entre sus extremos. Las longitudes de la tabla corresponden al recorrido ortogonal ejecutado. Para medir pavimento y proximidad a los ejes se clasifica la posición al final de cada paso del controlador de hasta 5 cm. La diferencia de 5 cm entre ida y vuelta en el hueco de P01 resulta de cómo el paso termina al cruzar el borde de la capa.

El archivo local `explora/pruebas/norte-b01.json` conserva la trayectoria de ida, la distancia mínima a ejes restringidos, los resultados por sentido y los intervalos de pavimento y de acceso atribuido.

## Verificación de las trece llegadas en Chrome

Al ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --lotes`, se combinaron las once trayectorias del [ensayo por ejes](Itinerarios-B01.md) con las dos de este control. El controlador de Explora compilado completó las trece idas y regresos sin colisiones ni recolocaciones entre ambos sentidos. Fueron 10.942,24 m y 219.114 pasos. Las trece polilíneas completas están cubiertas por el polígono local de B01. Se comprobó con la operación geométrica `covers` sobre el anillo del atlas. Siete itinerarios tocan o cruzan algún eje restringido en planta, lo cual exige revisar los encuentros antes de atribuirles permiso de paso.

La simulación usa recorridos de prueba. No certifica el estado de todos los tramos del barrio, los accesos reales ni las propuestas automáticas del botón «Ruta a pie».

## Trece alternativas sin cruces de ejes restringidos

El 29 de diciembre de 2026 se contrastaron los destinos de la [guía instalada](Guia-interior-B01.md) desde la Vila con los 34 ejes restringidos de B01. Seis rutas de la guía intersectan en planta al menos un eje. T1810 y T1910 cruzan Miguel de Cervantes, T1911 cruza Mossèn Cots, T2012 cruza el Camí del Mas de l’Artís y T2008 y T2009 cruzan el eje de Diana. T2008 también cruza Manuel Marquès. Son siete intersecciones puntuales. Cruzar una línea cartográfica no demuestra que se haya entrado en una propiedad ni que esté permitido el paso.

Se probó una alternativa para cada destino. La búsqueda favorece la máscara de vías y comprueba los cortes del límite entre celdas, incluso cuando los extremos y el punto medio están dentro. Conserva los destinos exactos mediante enlaces ortogonales finales. El control de los trece lotes exige 1,90 m de separación de los ejes restringidos porque el propio destino T1911 queda a 1,942 m de uno de ellos. El ensayo anterior de los dos lotes del norte conserva su criterio de 2 m.

| Destino | Ida (m) | Ida fuera de máscara (m) | Distancia mínima al eje restringido más cercano (m) |
| --- | ---: | ---: | ---: |
| T1810 | 771,00 | 0,60 | 1,903 |
| T1909 | 440,00 | 0,60 | 61,580 |
| T1910 | 608,94 | 0,60 | 1,939 |
| T1911 | 573,50 | 10,10 | 1,904 |
| T1912 | 777,50 | 0,60 | 63,970 |
| T2008 | 515,50 | 96,25 | 1,903 |
| T2009 | 257,50 | 0,60 | 1,903 |
| T2010 | 209,34 | 0,60 | 1,970 |
| T2011 | 446,50 | 0,60 | 68,202 |
| T2012 | 824,00 | 0,60 | 4,909 |
| T2109 | 260,00 | 0,60 | 59,387 |
| T2110 | 93,81 | 0,60 | 73,023 |
| T2111 | 343,50 | 0,60 | 71,336 |

En Chrome las 13 idas y vueltas sumaron 12.242,18 m y 244.848 pasos sin colisiones. El mayor salto de cota fue 9,49 mm por paso. Se comprobó la cobertura de cada línea por el perímetro y el retorno continuo al origen. El [contraste de superficies](Huecos-viales-B01.md) sitúa los huecos de T1911 en áreas peatonales y deja 14,047 m por sentido sin respaldo geométrico suficiente en T2008. Este último llega a Y −291,50 m, más allá del límite sur de la máscara central en Y −250 m. Las alternativas no sustituyen al botón «Ruta a pie» ni acreditan permisos.

Para reproducir el control con los datos locales, ejecutar `node trabajo/norte_b01.mjs --todos`, `node app/proyecto/pruebas/marcha-chrome-b01.mjs --interior --pavimento --lotes` y `python trabajo/alternativas_guia_b01.py`. El último comando verifica los hashes del juego, los destinos, las distancias y las intersecciones sobre las líneas completas.
