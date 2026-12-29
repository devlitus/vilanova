# Centrevila · Cinco aproximaciones a portales

**29 de diciembre de 2026.** La nueva marcha de ensayo desde la Vila hasta Pàdua 14 termina a **1,49 m** del [nodo de entrada](https://www.openstreetmap.org/node/4295458325) frente a 18,16 m en la [prueba inicial](Accesos-B01.md). La línea queda dentro de B01 con 11,4 cm de margen mínimo respecto al límite del atlas. Conviene verificar en calle tanto el portal como la continuidad del último tramo. Se conservan el juego y las rutas originales.

## Resultados del controlador

Se seleccionaron las cinco consultas del [contraste de portales](Portales-B01.md) con una sola entrada de la misma vía y número en 10 m y una llegada previa a más de 3 m de ese nodo. Las columnas de separación representan distancias en planta al nodo de OpenStreetMap. El radio de búsqueda se mide desde la posición catastral.

| Ficha | Dirección | Radio mínimo ensayado con coincidencia | Separación anterior | Nueva separación | Marcha por sentido |
|---|---|---:|---:|---:|---:|
| A-36 | Rambla Principal 76 | 5 m | 4,21 m | 1,49 m | 168,19 m |
| A-37 | Rambla Principal 82 | 5 m | 3,06 m | 1,50 m | 182,90 m |
| A-59 | Miguel de Cervantes 3 | 10 m | 4,97 m | 1,50 m | 111,13 m |
| A-72 | Pàdua 14 | 10 m | 18,16 m | 1,49 m | 261,83 m |
| A-75 | Caputxins 25 | 10 m | 5,12 m | 1,52 m | 129,44 m |

El controlador `walk` completó las cinco idas y vueltas sin recolocar al jugador entre sentidos. Recorrió 1.706,98 m en 34.210 pasos de hasta 5 cm, sin colisiones ni salidas del barrio. El mayor salto de cota fue de 2,49 mm por paso. Se midieron hasta 1,05 m por sentido fuera de la máscara viaria en el arranque de la Vila, contando pasos según su punto final.

## Criterios y límites

Se proyectó cada nodo de [OpenStreetMap y sus colaboradores](https://www.openstreetmap.org/copyright) sobre el módulo de fachada más próximo de la finca. Los cinco quedan a menos de 2 cm de su respectivo segmento en planta. El punto de observación se situó 1,50 m hacia fuera, según la normal de cada módulo. En A-75 Catastro identifica parcela. En A-72 se excluyó el número 14B. Las cinco posiciones requieren validación de campo.

Se usó `routeB01` con las colisiones de Explora y se exigió la máscara viaria salvo en un radio de 1 m del inicio, donde aparece el jugador. Se excluyeron las celdas que pudieran tocar una banda de 1 m alrededor de los 34 ejes restringidos y los dos bolardos. Shapely comprobó las líneas completas frente al perímetro y las restricciones. La separación mínima de ese conjunto fue 1,18 m en A-37. Esta banda de ensayo no mide el ancho de las vías ni prueba permisos de paso.

## Reproducción local

Desde la raíz, con las tablas de accesos y la red de B01 disponibles, ejecutar `python -B trabajo/portales_b01.py` y después `node trabajo/aproximaciones_portales_b01.mjs`. El [script](../trabajo/aproximaciones_portales_b01.mjs) guarda las líneas y las mediciones de cada sentido en `explora/pruebas/aproximaciones-portales-b01.json`. El ensayo en Node.js se repitió con el controlador compilado en Chrome mediante `node app/proyecto/pruebas/marcha-chrome-b01.mjs --portales`. Las cinco idas y vueltas coincidieron en pasos, distancias y máximos cambios de cota. El registro queda en `explora/pruebas/chrome-b01/portales.json`. El resultado no certifica el recorrido en Blender.
