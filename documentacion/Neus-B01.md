# Centrevila · Entrada de Sant Antoni Abat en les Neus

**29 de diciembre de 2026 · T2011 · 609995121-01.** El paso de 1,882 m termina en la entrada de la parroquia, en el número 1 de la Plaça de les Neus. La pared del paseo de escritorio ocupa el extremo. Desde la llegada de la plaza se pudo caminar **hasta 46 cm antes de la entrada y volver sin colisiones**. El tramo completo sigue pendiente en el [balance de escritorio](Marcha-escritorio-B01.md).

## Por qué difieren los dos paseos

La copia local de [OpenStreetMap](https://www.openstreetmap.org/copyright) en `app/proyecto/geodatos/centro.osm` identifica el nodo [5777318152](https://www.openstreetmap.org/node/5777318152) como entrada desde el 22 de julio de 2018. Comparten ese nodo el paso peatonal 609995121, con pendiente ascendente en la revisión del 12 de junio de 2020, la plaza 158019152 y el contorno de la iglesia 609995145, revisado el 26 de noviembre de 2022. Estas fechas corresponden a los objetos cartográficos locales. Falta comprobar el umbral actual.

| Comprobación | Resultado |
|---|---|
| Geometría de Blender 5.3.1 | Se lanzaron rayos desde el cruce 5777318138 hacia la entrada a 0,10, 0,45, 1,35, 1,60, 2 y 4 m de altura. Los seis chocaron con la cara 18 de «Parròquia de Sant Antoni Abat», a 0,29 mm del extremo en planta. Esta precisión corresponde al modelo. |
| Rejilla de escritorio | `trabajo/walls.py` toma secciones a 0,45 y 1,35 m. `trabajo/grid.py` dibuja los muros con tres píxeles de grosor en la rejilla de 25 cm. El extremo se redondea a la celda ocupada de X −185,25 e Y 215,25. La ida se detuvo a 27,1 cm del destino tras seis pasos acortados. La vuelta no pudo empezar. |
| Huella de Explora | El cuerpo catastral 3149711CF9634N_part1 queda a 22,2 cm del extremo. Al repetir el redondeo de `explora/taller/barrio.py`, el píxel ocupado más cercano de ese cuerpo está a dos celdas del píxel de destino, por encima del umbral de 1,42 celdas. La distancia rasterizada y la geométrica difieren. |
| Controlador de Explora | Con la rejilla empaquetada y los obstáculos de la versión local, el jugador completó el eje y regresó sin reinicio en 84 pasos de hasta 4,5 cm sin colisiones. La cota interpolada subió de 4,567 a 4,676 m en la ida. Son cotas relativas al modelo. |

## Aproximación de prueba en Blender

Se usó el destino 4 de la escena, X −192 e Y 211, y el cruce original, X −184,689610 e Y 213,567553. En el eje de acceso se detuvo al jugador en X −185,107728 e Y 214,927038. El retroceso de 46 cm deja libre la celda y es inferior a la cuarta parte de la longitud del tramo, según el criterio de [aproximación](Marcha-B01.md). Un rayo vertical encontró la superficie de «Plaça de les Neus» a Z 0,022 m en esa parada.

El controlador `Paseo.move` volvió por el cruce al mismo punto de partida sin reiniciar la posición. Se midieron **18,341 m, 410 pasos, cero colisiones y error de retorno de 0 m**. La parada se ensayó en memoria. Liberar el extremo de la rejilla dejaría al jugador sobre una fachada cerrada en la escena. Antes de cambiar la geometría se necesitan referencias del portal, del desnivel y de la anchura disponible. No se modificaron el juego, la escena ni la plaza.

Para repetir el [ensayo](../trabajo/neus_b01.py), ejecutar `python trabajo/neus_b01.py` desde la raíz con los datos locales, Node, las bibliotecas de geodatos y Blender 5.3. El registro queda en `explora/pruebas/neus-b01.json`. Se simularon los dos controladores, sin interacción con las ventanas de juego ni prueba de teclado físico.
