# Centrevila · Paso junto a dos bolardos y enlace de Lleida

**28 de diciembre de 2026.** Explora permite caminar a ambos lados de los dos puntos donde OpenStreetMap sitúa bolardos. Las celdas centrales están libres tanto en el paquete de base como en la rejilla que consulta el controlador. El acceso a pie por Lleida sigue clasificado como estimado. En Mossèn Cots se conserva la restricción `access=destination` de los dos ramales. Allí los recorridos sirven para diagnosticar la geometría del juego. [Inventario de barreras](Barreras-B01.md) · [Clasificación de accesos](Red-B01.md)

## Separación lateral y prueba de marcha

La tabla expresa distancias en metros desde el eje. Izquierda y derecha corresponden al sentido de referencia que se indica debajo. Se midieron siete secciones dentro de los dos metros anteriores y posteriores a cada nodo.

| Bolardo | Primera celda ocupada en la sección del nodo, izq. / der. | Fin de superficie viaria libre en esa sección, izq. / der. | Menor distancia viaria libre entre las siete secciones, izq. / der. |
| --- | ---: | ---: | ---: |
| N6093975978 · Lleida (T1909) | 2,44 / 2,75 | 2,44 / 2,47 | 2,22 / 2,27 |
| N6534464202 · Mossèn Cots (T2011) | 1,22 / 1,34 | 1,22 / 1,34 | 1,09 / 1,18 |

**Carrer de Lleida.** Desde el límite T1909–T1910 hacia el nodo N7141537950, la trayectoria izquierda mantuvo una distancia mínima de 0,75 m al centro cartográfico durante 55,231 m. La derecha pasó a un mínimo de 1,00 m y midió 55,731 m. Ambas se completaron también en sentido inverso. La fuente describe la calle como `living_street` y el bolardo como `fixed`, con edición del nodo fechada el 16 de noviembre de 2026. El eje carece de etiqueta explícita `foot`.

**Carrer de Mossèn Cots.** Desde N5777318140 hacia N1134137699, la trayectoria izquierda pasó a un mínimo de 1,00 m del centro cartográfico en 24,686 m y la derecha a 0,75 m en 24,186 m. Ambas se reprodujeron en sentido inverso en el ensayo aislado. La edición del nodo, fechada el 18 de enero de 2023, registra el bolardo sin especificar su tipo. La vía está etiquetada como `service` con `access=destination` y carece de `foot`. La autorización para atravesar los ramales a pie queda pendiente.

Los cuatro itinerarios laterales se completaron con cero colisiones y cotas finitas. Las medidas describen una rejilla de 25 cm y las distancias al centro cartográfico. Para determinar el ancho libre real hacen falta el tamaño y la ubicación del bolardo, la posición de los bordes y la comprobación de los accesos en calle. [Datos cartográficos de OpenStreetMap y sus colaboradores](https://www.openstreetmap.org/copyright)

## Cruce T1909–T1910 por Lleida

El límite de lotes está a **50,910 m** del bolardo siguiendo el eje del juego. Se cruzó desde N1140773745 en T1910 hasta un punto a 2 m del centro del bolardo en T1909, y a la inversa. Cada sentido recorrió **64,005 m y 1.281 pasos**, con cero colisiones y un cambio máximo de cota de 1,29 mm por paso. El itinerario cruza el límite y termina en la aproximación anterior al bolardo. El enlace queda comprobado geométricamente en Explora con acceso estimado. La continuación por los laterales corresponde a los ensayos separados de la sección anterior.

## Reproducción

Ejecutar `node trabajo/bolardos_b01.mjs` desde la raíz después de generar [la red](Red-B01.md) y [el inventario de barreras](Barreras-B01.md). El [script](../trabajo/bolardos_b01.mjs) compara la rejilla de base y la de `Streets`. Mide hasta el borde de la primera celda ocupada o de la que interrumpe la superficie viaria libre. Aplica `walk` en pasos de hasta 5 cm. Cada paso terminado queda dentro de B01 y en superficie viaria libre. Se usó un radio analítico de 0,75 m para apartar la polilínea del centro registrado. Ese radio es un parámetro de la prueba.

El archivo local `explora/pruebas/bolardos-b01.json` conserva las secciones, polilíneas, etiquetas, distancias y resultados por sentido. Identifica los tres itinerarios de Lleida para su reproducción en Chrome y los dos de Mossèn Cots para el diagnóstico de geometría en Node.

## Repetición en Chrome

Al ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --bolardos`, el controlador compilado reprodujo los tres itinerarios de Lleida y regresó al inicio de cada uno sin recolocar al jugador entre ida y vuelta. Completó 349,934 m sin colisiones. Las seis marchas coincidieron con Node en pasos, distancia y salto máximo.

También se renderizaron por separado los seis trayectos con W y giro automático. El cambio de lote se completó en 356 fotogramas por sentido. En la llegada a dos metros del punto cartográfico se ve la calzada despejada y no se distingue el bolardo. El retorno muestra el rótulo de Recreo en el cruce. Las capturas y el registro `bolardos.json` quedan en la carpeta local `explora/pruebas/chrome-b01/`.
