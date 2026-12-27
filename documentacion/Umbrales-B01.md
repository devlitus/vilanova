# Centrevila · De los arcos de la Vila a Cotxes

**27 de diciembre de 2026.** La simulación en Explora completó la ida y vuelta por el perfil de 75,681 m. La web central admite el cruce de los seis arcos, pero cuatro puntos del mismo trazado están ocupados al llegar a Cotxes. **Queda pendiente medir los umbrales sobre el terreno.** Esta revisión conserva las escenas y las plazas independientes.

## Los seis huecos de la salida

En `Vilanova - Paseo.blend`, Blender 5.3.1 midió el frente de `Porxos · w699300073` de oeste a este. Cada arco tiene **2,853 m de luz a Z 0,20 m** y **2,933 m a Z 1,60 m** entre apoyos. La altura central libre desde el suelo es de **4,565 m**. Los rayos verticales en el eje y a ±0,58 y ±1 m de cada hueco dieron Z 0,022 m de maqueta en los 30 puntos. El controlador de ambas versiones web cruzó cada eje de −1 a +1 m y de vuelta.

La tabla compara el desnivel desde el lado de la plaza hasta el interior del porche, entre −0,58 y +0,58 m. Las posiciones son metros locales del proyecto. Las tres últimas columnas están en centímetros.

| Arco | X | Y | Explora | MDT de 1 m | MDT de 50 cm |
|---|---:|---:|---:|---:|---:|
| 1 | −4,396 | 20,079 | 1,98 | 7,48 | 5,03 |
| 2 | −1,090 | 21,586 | 1,98 | 0,87 | 1,14 |
| 3 | 2,216 | 23,092 | 1,98 | 4,87 | 4,97 |
| 4 | 5,523 | 24,599 | 1,98 | 4,05 | 4,97 |
| 5 | 8,829 | 26,106 | 1,98 | 0,50 | 0,00 |
| 6 | 12,135 | 27,612 | 1,99 | 4,43 | 6,77 |

El plano regularizado de Explora explica la escasa variación entre huecos. Los dos modelos digitales del terreno (MDT) proceden del ciclo LiDAR 2021–2023 del ICGC. Interpolar bajo el edificio puede mezclar terreno exterior y zonas ocultas. Estas diferencias no demuestran la presencia de escalones.

## Corte continuo hasta Cotxes

Se siguieron los 761 puntos de `explora/taller/perfil-B01.csv`, desde (−3, 9) hasta (12, 71). El jugador atraviesa el segundo arco y gira bajo el porche. En Blender, el pavimento pasa de Z 0,035 a 0,022 m entre los metros 10,96 y 11,05. El primer y último rayos que encuentran el porche por encima del recorrido se sitúan en los metros 11,45 y 30,08. La altura libre mínima muestreada es de 4,533 m en el metro 12,35. Al pasar por Caputxins y entrar en Cotxes la base continúa en Z 0,022 m.

Explora sube **0,997 m** frente a 1,052 m en el MDT de 1 m y 1,044 m en el de 50 cm. La cota de apoyo incluye los 2,6 cm que añade `explora/src/escena.js` en la Vila. Al repetir el cálculo, la discrepancia máxima con el perfil guardado fue inferior a 0,006 mm. En la web central los cuatro puntos ocupados están entre los metros 57,04 y 57,34, cerca de (8,4, 56,5).

**Paso lateral verificado en ambas versiones.** El recorrido alternativo mide 75,920 m por sentido. Se desplaza gradualmente 0,75 m al oeste entre Y 53 y 56, mantiene esa separación hasta Y 57 y regresa al trazado inicial en Y 60. Los dos controladores completaron la ida y vuelta sin recolocar al jugador. En la web central también pasó el control de banda en ambos sentidos en ese tramo y quedaron libres los ocho puntos vecinos de cada muestra a desplazamientos de ±25 cm en X, Y o ambos. Es una holgura de la rejilla. La anchura libre física requiere comprobación. El resultado figura en `alternativa` del JSON y conserva el trazado original del juego.

## Bordes de las seis plazas

Se repitieron los cortes de 4 m de la revisión 03 con el controlador `walk` en ambos sentidos, sin desvíos y con obstáculos. Cada corte tiene siete muestras a −2, −1, −0,58, 0, +0,58, +1 y +2 m. Los cocientes indican cortes completados en ambos sentidos sobre cortes dentro de la versión. Una entrada ancha puede incluir varios cortes y muchos de los demás atraviesan fachadas. Estos recuentos no equivalen a accesos públicos.

| Plaza | Web central | Explora | Mayor desnivel en 1,16 m | Mediana de la diferencia absoluta con MDT de 1 m |
|---|---:|---:|---:|---:|
| P01 Vila | 18/160 | 18/160 | 5,57 cm | 3,16 cm |
| P02 Cotxes | 24/63 | 19/63 | 1,89 cm | 2,59 cm |
| P03 Miró de Montgròs | 9/74 | 7/74 | 1,18 cm | 2,42 cm |
| P04 Neus | 26/164 | 26/164 | 1,56 cm | 1,55 cm |
| P05 Cols | 8/58 | 14/114 | 3,26 cm | 4,22 cm |
| P06 Soler i Gustems | 17/120 | 16/120 | 2,27 cm | 1,97 cm |
| **Total** | **102/639** | **100/695** | | |

Las dos últimas columnas consideran los cortes superados en Explora. Se compara el desnivel entre ±0,58 m y la cota interior a +0,58 m, sumando a la Z de Explora la referencia de 17,155 m reconstruida con el filtro del centro. El script reprodujo los 63.001 valores de `relieve.bin` dentro de una millonésima de metro. Esa concordancia comprueba el cálculo con las mismas fuentes.

En Cols, 56 cortes rebasan el límite jugable central de ±248 m. En 43 de los 114 falta la cota de ciudad a +0,58 m. Ocho de esos 43 permiten el cruce en Explora, en las secciones 98, 99, 101–103 y 112–114. Mantenerlas identificadas para el contraste del borde norte. En Neus sigue pendiente comprobar la escalinata y los laterales de Sant Antoni.

## Reproducción y cierre

Ejecutar `python trabajo/umbrales_b01.py` desde la raíz con Node y Blender 5.3 disponibles. La variable `BLENDER_EXE` permite indicar otra ruta del ejecutable. El [script](../trabajo/umbrales_b01.py) guarda en `explora/pruebas/umbrales-b01.json` las intersecciones, coordenadas, cotas y resultados de ida y vuelta. Usa los cortes de `documentacion/fuentes/plazas/Revision03/datos`, el [terreno web](Fidelidad-web.md) y el recorte local de 50 cm (`Revision-plazas.md`). Los residuos máximos de conversión de tonos son 3,23 y 1,24 cm respectivamente. Ambos proceden de controles reservados del propio servicio.

Para cerrar la comprobación hacen falta secciones o mediciones fechadas a ambos lados de los umbrales, con anchos libres y cotas de los apoyos, y contrastar sobre el terreno qué huecos y entradas de las seis plazas son públicos. Repetir después esos itinerarios desde los lanzadores con la cámara a pie. El ensayo ejecutó los controladores web y leyó la geometría de escritorio sin abrir una sesión interactiva.
