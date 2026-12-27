# Centrevila · Cuatro vistas alternativas a pie de calle

**27 de diciembre de 2026.** El controlador de Explora permitió caminar desde la Plaça de la Vila a cuatro puntos de observación y regresar sin colisiones. En las doce líneas de visión horizontales ensayadas, la primera huella catastral corresponde a la finca buscada. Estas vistas complementan las [aproximaciones iniciales](Accesos-B01.md). La prueba localiza fachadas del modelo. La identidad histórica, el uso público del itinerario y las puertas reales requieren contraste independiente.

| Ficha | Lote | Módulo | Cámara X, Y (m) | Distancia al centro del módulo | Marcha por sentido |
|---|---|---:|---|---:|---:|
| A-23 · Sant Antoni 13 | T2011 | 5 | −24,50 / 325,50 | 3,65 m | 371,84 m |
| A-47 · Sant Josep 14 | T2011 | 4 | −205,25 / 438,50 | 4,95 m | 579,35 m |
| A-68 · Vila 7 | T2010 | 2 | 14,75 / −43,00 | 5,29 m | 115,42 m |
| A-72 · Pàdua 14 | T2111 | 1 | 48,50 / 222,00 | 1,72 m | 325,70 m |

A-23 mira de frente al módulo próximo a la dirección. En A-47 se alcanzó la finca prolongando el recorrido anterior más allá del último eje identificado. En A-72 el límite de B01 restringe la distancia de observación. El encuadre cercano puede excluir parte del alzado.

**A-68 tiene dos vistas distintas.** La ruta de la tabla termina en la trasera modular. Para observar el Ayuntamiento desde la plaza, el campo `municipal` conserva la posición inicial P01 (−3, 9) y orienta la cámara hacia el eje del reloj. Se usó el centro en planta de los vértices situados por encima de 18,30 m de la pieza `Ajuntament · fachada y reloj` de `app/proyecto/geodatos/origen.json`. La distancia horizontal al objetivo es 22,73 m. Este encuadre adicional queda fuera de las doce comprobaciones de huella y no añade una ruta.

## Evidencia y límites

- Los cuatro puntos están dentro de B01, en celdas libres de la capa viaria de Explora y en el lado exterior del módulo. Desde cada cámara se trazó una visual central y dos laterales. Se descartaron cruces con otros segmentos de fachada y celdas ocupadas hasta 80 cm del muro. Para comprobar también esa franja, se prolongó cada visual 25 cm más allá del módulo y se cruzó con las huellas de `atlas/datos/cuerpos.geojson`. La mayor diferencia entre el módulo y el primer contacto fue de 9 mm. Es una comparación entre dos representaciones del proyecto, sin valor de precisión topográfica. Esta prueba en planta no detecta vuelos, rótulos ni todos los elementos del renderizado.
- Se conservaron los itinerarios anteriores hasta el punto de aproximación en A-23, A-47 y A-72. En A-68 se tomó el tercer vértice de la ida, dentro de la plaza, para buscar el paso hacia la trasera. Los enlaces nuevos usan vecinos ortogonales de la capa viaria de 25 cm dentro de B01, en un radio de 65 m del punto de partida del enlace. No se asigna a estas celdas una autorización de tránsito.
- Los ocho recorridos suman 2.784,63 m y 55.790 pasos de hasta 5 cm. El controlador `walk` recorrió cada ida y el regreso inverso sin recolocar al jugador. Todas las posiciones al final de cada paso fueron libres y quedaron en B01. Las cotas fueron finitas. El salto máximo fue de 2,67 mm. Se acumularon 25,69 m de pasos terminados fuera de la capa viaria, incluidos 11,60 m de ida y 11,65 m de vuelta en A-68. Esa parte requiere revisión del pavimento y del paso por la plaza.

## Reproducción

Tras generar [los recorridos de patrimonio](Accesos-B01.md), ejecutar `node trabajo/vistas_b01.mjs` en la raíz con Python y las bibliotecas geográficas locales. El [script](../trabajo/vistas_b01.mjs) usa `explora/datos/frentes.json` y ordena los módulos de cada referencia según su aparición en ese archivo. Busca una distancia cercana a 6 m y favorece la vista frontal del módulo de referencia. Los ejes de partida proceden del [inventario viario](Red-B01.md) basado en [OpenStreetMap](https://www.openstreetmap.org/copyright).

La evidencia local `explora/pruebas/observacion-b01.json` conserva los cuatro identificadores, cámaras, objetivos, rayos, contactos de huellas, recorridos y medidas por sentido. Para repetir cada vista se usa la primera persona de Explora con `x`, `y`, `yaw` y `pitch` del registro. Los ángulos están en radianes.
