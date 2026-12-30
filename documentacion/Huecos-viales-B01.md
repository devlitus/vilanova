# Centrevila · Huecos de la máscara en T1911 y T2008

**29 de diciembre de 2026.** El ensayo desde la Vila hasta el carrer de la Bomba (T1911) tiene respaldo en polígonos peatonales para todos los pasos que la máscara dejó sin clasificar. En el recorrido hacia el carrer de Josep Llanza (T2008) quedan **19 intervalos que suman 14,047 m por sentido** sin cobertura en las geometrías y anchuras ensayadas. Las dos líneas completas quedan dentro del perímetro de B01 y a 1,90 m o más de los ejes restringidos. La prueba se refiere a los trazados de ensayo de `norte_b01.mjs --todos`. El juego y las plazas se han mantenido intactos.

## Origen común y llegada a T1911

En cada ruta, los 0,60 m al salir de la Vila y los 0,65 m al regresar están íntegramente dentro de la relación peatonal 8487914, incluido el control del anillo interior. El generador de la máscara lee vías individuales de `centro.osm` y omite esa relación multipoligonal. La diferencia de 5 cm procede de clasificar cada paso por su punto final.

En T1911 los otros dos huecos, de 8,75 y 0,75 m, quedan dentro del área peatonal de la Plaça de Sant Antoni, vía 161462401, en ambos sentidos. El área figura en el extracto territorial de OpenStreetMap y falta en el recorte de `centro.osm` que usa la máscara. El eje de servicio 98110933 del carrer de la Bomba mantiene la restricción `access=destination`. La prueba no cambia ese permiso ni acredita las condiciones reales de paso.

## Límite sur y llegada a T2008

La máscara central de Explora tiene 3.601 filas de 25 cm y empieza en Y = −250 m. En el hueco del sur, los 1.913 finales de paso de ida y los 1.912 de vuelta consultan filas negativas. La falta de datos de pavimento se contabiliza como hueco. Para la colisión, `explora/src/rutas.js` usa otra rejilla al sur, con celdas de 50 cm. Los recorridos no registraron colisiones.

| Respaldo cartográfico del hueco sur, sin doble conteo | Ida (m) | Vuelta (m) |
| --- | ---: | ---: |
| Área peatonal de Rambla Principal, vía 680786862 | 17,747 | 17,697 |
| Bandas de ejes peatonales, incluida la acera y el cruce de l’Havana | 62,570 | 62,570 |
| Banda del eje residencial de Josep Llanza, acceso estimado | 1,285 | 1,285 |
| Fuera de las anteriores | 14,047 | 14,047 |
| **Longitud del hueco sur** | **95,650** | **95,600** |

Las cifras se redondean por separado. Se aplicó la mitad del ancho de `global/datos/red.geojson` a cada lado de los ejes recortados de [la red B01](Red-B01.md), excluyendo los restringidos. Los anchos de 2,10 m de las vías 680994106 y 679009877 de l’Havana son estimaciones por tipo. Los 20 m de Rambla Principal (49455836) y los 3 m de Josep Llanza (98003525) proceden de etiquetas OSM. Las bandas representan una aproximación y no demuestran la existencia de una acera continua.

El mayor intervalo pendiente mide 2,738 m y se encuentra entre los metros 439,281 y 442,019 de la ida. Conviene contrastar primero esa conexión entre Rambla Principal y l’Havana, después los tramos restantes y la llegada a Josep Llanza. Falta comprobar la superficie y los anchos libres reales. El programa imprime los 19 intervalos para ambos sentidos.

## Repetición

En la raíz del proyecto, ejecutar `node trabajo/norte_b01.mjs --todos` para regenerar el registro local y luego `python -X utf8 trabajo/huecos_viales_b01.py`. El [control](../trabajo/huecos_viales_b01.py) reconstruye las líneas de cada hueco conservando todos los giros y contrasta los dos sentidos en las coordenadas del juego.

Fuentes locales de [OpenStreetMap y sus colaboradores, ODbL](https://www.openstreetmap.org/copyright). El extracto `global/fuentes/ejes.json` es del 19 de diciembre de 2026. En `app/proyecto/geodatos/centro.osm`, sin fecha de extracción en su cabecera, la relación de la Vila consta en versión 7 del 22 de diciembre de 2024.

## Continuidad de la alternativa sur · 30 de diciembre de 2026

Se conservan los primeros 419,85 m desde la Vila, el destino exacto en Josep Llanza y el margen exigido de 1,90 m a los ejes restringidos. La nueva línea sustituye los 95,65 m finales de ida por 99,95 m. **Los 14,047 m sin cobertura pasan a cero en el nuevo trazado**. El resultado corresponde a la unión de las mismas bandas viarias y el área peatonal de la Rambla. El ensayo anterior sigue disponible para reproducir la comparación. La guía instalada del juego no cambia.

| Tramo sur por sentido | Metros |
| --- | ---: |
| Área peatonal de la Rambla | 19,323 |
| Bandas de ejes peatonales fuera de esa área | 76,325 |
| Banda de acceso estimado | 4,302 |
| Sin cobertura | 0,000 |

El [control](../trabajo/sur_b01.py) usa una rejilla de búsqueda de 10 cm en la ventana sur. Mantiene la máscara de colisiones litoral de 50 cm, descuenta las huellas de edificio y elimina cinco capas ortogonales de nodos antes de buscar la conexión. Comprueba después las líneas completas. El recorrido queda a 0,480 m o más del límite de Centrevila con redondeo al milímetro y a 1,903 m del eje restringido más cercano. La distancia mínima desde la parte nueva al borde de la unión de bandas recortada es de 0,229 m. Los anchos heredados son cartográficos. Falta acreditar el paso real y en particular el acceso de los 4,302 m estimados.

El controlador de Explora completó 519,80 m y 10.396 pasos por sentido. La ida y el regreso continuos acumularon 1.039,60 m sin colisiones, con un salto de cota máximo de 2,451 mm por paso. Chrome confirmó los resultados y las 1.454 comparaciones de regresión coincidieron. Las dos marchas en primera persona por los 99,95 m del sur con W simulada y giro automático emplearon 760 fotogramas cada una. La ida terminó con el rótulo Carrer de Josep Llanza y la vuelta en Rambla Principal.

Después de generar las alternativas previas, ejecutar `python trabajo/sur_b01.py` y `node app/proyecto/pruebas/marcha-chrome-b01.mjs --sur`. Las líneas, los registros del controlador y las capturas quedan en local en `explora/pruebas/`.

## Cruce con las 953 huellas de edificio

El [visor local de T2008](../explora/pruebas/Sur-B01.html) superpone las dos variantes sobre la ortofoto del ICGC de 2025 y el plano topográfico 1:1.000. El tramo entre la Rambla y Josep Llanza queda en buena parte en sombra. No se pueden deducir de la foto las dimensiones de los obstáculos a ras de suelo.

El contraste con las huellas del atlas detecta dos intersecciones en planta de la antigua alternativa con la finca 3244610CF9634S, Rambla Principal 106B. Ocupan 0,110 m de trazado en total, entre los metros 438,481 y 438,507 y entre los metros 447,190 y 447,274 desde la Vila. Esto explica por qué conviene contrastar la línea completa además de la rejilla de colisiones. No demuestra una penetración en la fachada real.

La variante corregida pasa a 0,616 m de esa huella. No se detectan intersecciones con ninguna de las 953 huellas en los trece ensayos tras sustituir T2008 ni en las trece propuestas de la guía instalada desde la Vila. La distancia mínima a una huella en los 519,80 m del recorrido revisado es de 0,321 m.

Para repetir, generar primero los registros de la guía y las alternativas con `--interior --pavimento --sur` en la prueba de Chrome. Guardar [t2008-2025.png](https://geoserveis.icgc.cat/servei/catalunya/orto-territorial/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ortofoto_color_2025&STYLES=&FORMAT=image/png&CRS=EPSG:25831&BBOX=393140,4564125,393220,4564205&WIDTH=640&HEIGHT=640) y [t2008-topo.png](https://geoserveis.icgc.cat/icc_ct1m/wms/service?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=V21_PL,V22_PL,V21_LN,V22_LN&STYLES=&FORMAT=image/png&SRS=EPSG:25831&BBOX=393140,4564125,393220,4564205&WIDTH=500&HEIGHT=500) del ICGC en `explora/pruebas/`. Ejecutar `python trabajo/contraste_sur_b01.py`. Los fondos y los trazados se conservan solo en local.

## Aviso de llegada en Josep Llanza · 30 de diciembre de 2026

**El juego reconoce la llegada a T2008 desde la banda de la acera de Josep Llanza.** La posición exacta del destino sigue en el eje residencial a efectos del inventario. Está a 0,488 m de su línea central y a 1,737 m de la unión de las bandas peatonales y el área de la Rambla. Ningún itinerario contenido íntegramente en esas bandas puede terminar en ese punto. El destino y la guía de Explora se han conservado.

La [acera de Josep Llanza](https://www.openstreetmap.org/way/680994107), la [acera de l’Havana](https://www.openstreetmap.org/way/680994106) y el [paso del cruce](https://www.openstreetmap.org/way/679009877) se encuentran en el [nodo 6357797051](https://www.openstreetmap.org/node/6357797051). El [eje residencial](https://www.openstreetmap.org/way/98003525) indica aceras a ambos lados. La [respuesta municipal sobre el espejo del cruce, página 5](https://www.vilanova.cat/doc/doc_61862525.pdf#page=5) identifica la esquina. Ninguna de esas referencias mide el ancho libre actual. Se mantiene la anchura de ensayo de 2,10 m para las aceras.

### Dos pruebas independientes en Chrome

1. Desde la Vila se recorrieron los primeros 513,50 m de la alternativa y se volvió sobre la misma línea sin reiniciar la posición. Fueron 20.540 pasos, 1.027 m y cero colisiones. Los 93,65 m del tramo sur hasta esa parada quedan dentro del área de la Rambla y las bandas peatonales con 0,452 m de margen mínimo. Se omiten los últimos 6,30 m de la alternativa exacta, incluidos los 4,302 m de acceso estimado.
2. En la última recta, a 3,80 m de la parada de ensayo, se abrió el menú B y se eligió «Ruta a pie» a T2008. Se dirigió W por esa recta y se comprobó el aviso real de llegada y el cierre de la guía. Se repitió con tres intervalos de animación impuestos. La guía comprueba la distancia después de acumular más de 0,80 m de movimiento y reconoce el destino por debajo de 3 m. La posición del aviso puede variar al venir desde más lejos.

| Intervalo | Distancia al destino al aparecer el aviso | Al eje de acera | Al eje residencial |
| --- | ---: | ---: | ---: |
| 25 ms | 2,816 m | 0,371 m | 2,586 m |
| 50 ms | 2,766 m | 0,484 m | 2,416 m |
| 90 ms | 2,766 m | 0,484 m | 2,416 m |

Las tres posiciones están dentro de la banda de la acera y fuera de la banda residencial de 3 m de ancho. Es una comprobación virtual. No prueba la situación física de la acera ni un recorrido guiado completo con teclado desde la Vila. La prueba de los 519,80 m hasta el destino exacto sigue contabilizando el acceso estimado.

Para repetir con los datos locales de la alternativa sur, ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --acera` y `python trabajo/acera_b01.py`. El segundo comando valida la versión del paquete y las tres posiciones frente a la red. Los registros y las capturas quedan en `explora/pruebas/chrome-b01/`.

Después de ejecutar la prueba de llegada, repetir `python trabajo/contraste_sur_b01.py`. En el [visor de T2008](../explora/pruebas/Sur-B01.html), **Ampliar la llegada** centra la vista en el destino y muestra el radio de 3 m, las posiciones registradas y los enlaces a las tres capturas locales. Los avisos de 50 y 90 ms coinciden en el plano. El aumento cambia la escala de visualización sin añadir precisión a la ortofoto.
