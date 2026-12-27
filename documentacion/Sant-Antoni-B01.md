# Centrevila · El paso de Sant Antoni y el Pont del Nin

**27 de diciembre de 2026 · B01-T2011.** Hay evidencia del paso bajo el edificio. En la copia distribuida de Explora una pared cierra cada boca. El ensayo aislado permite recorrer el eje en ambos sentidos al modificar la colisión en memoria. Faltan las dimensiones libres del arco y la comprobación de campo. La entrega conserva el bloqueo descrito en [Encuentros de B01](Encuentros-B01.md).

## Identificación y geometría de origen

El [Ayuntamiento](https://www.vilanova.cat/directori/detall?id=40577) sitúa el Pont del Nin o del Negrell en el número 1 del carrer de Sant Antoni. La [guía de turismo, páginas 26–27](https://vilanovaturisme.cat/doc/doc_10604379.pdf#page=14) lo identifica desde Plaça Llarga. [Pobles de Catalunya](https://www.poblesdecatalunya.cat/element.php?e=771) lo documenta en esa calle con referencias fotográficas de 2006 y 2017. El atlas asocia la finca `3349309CF9634N` al **número 2**. La correspondencia del cruce se establece por posición y eje viario. La numeración del monumento y la de la finca se conservan por separado.

- **Catastro INSPIRE BU 08308**. Los metadatos de `app/proyecto/geodatos/BU08308.zip` llevan fecha de 21 de agosto de 2026. El GML de la parte 3 registra una versión iniciada el 2 de julio de 2008, una huella de 15,7803 m² en EPSG 25831, precisión horizontal estimada de 0,10 m y tres plantas sobre rasante. El polígono del edificio y el de esta parte carecen de anillos interiores. El único hueco de la parte 4 coincide con la parte 1. Ninguno representa la sección vertical del arco. La huella de la parte 3 en el atlas reproduce el GML con menos de 1 mm de diferencia numérica al reproyectar.
- **[OpenStreetMap](https://www.openstreetmap.org/way/802728494)**. En `global/fuentes/ejes.json`, extracto del 19 de diciembre de 2026, el trazado bajo el edificio está marcado como `building_passage` y `living_street`. El eje continuo corta la huella entre (23,580, 319,959) y (27,276, 319,904) en coordenadas locales. Los **3,697 m** miden el recorrido cubierto en planta. La anchura de 4,5 m de `global/datos/red.geojson` procede del tipo de calle. No hay medidas de luz ni de gálibo en las etiquetas. El acceso sigue clasificado como estimado.
- **Altura**. En `global/datos/alturas.csv`, las 14 muestras LiDAR de la parte 3 dan una base de 6,972 m y una cubierta de 15,932 m, con 8,960 m de altura total. El dato de cubierta no determina la altura interior del paso.

## Comprobación de la entrega web

El [verificador](../trabajo/sant_antoni_b01.py) decodifica `explora/datos/barrio.js` y busca el contorno catastral en los vértices. Encuentra un solo cuerpo con ocho vértices y diez triángulos. La cubierta está a Z local 12,863 m y los cuatro laterales llegan hasta el anillo inferior, entre Z 3,253 y 3,513 m. Cada lateral consta de dos triángulos que comparten una diagonal. Además, `explora/datos/frentes.json` coloca en esas dos caras módulos de tipo 5 de 4,412 y 4,635 m. Una corrección visual tendría que revisar ambos frentes junto con la planta baja y su máscara de colisión.

## Ensayo aislado

Ejecutar `python -X utf8 trabajo/sant_antoni_b01.py` en la raíz con Python, las bibliotecas geográficas del proyecto, Node.js y los datos de [marcha](Marcha-B01.md). La salida local queda en `explora/pruebas/sant-antoni-b01.json`.

El control usa la rejilla original con `Streets` y `walk`. El ensayo vuelve a construir `Streets` con una copia de la base, manteniendo el pavimento, el relieve y la aplicación de obstáculos. Permite 52 celdas que estaban cerradas en tres filas de centros a Y 319,75, 320,00 y 320,25 m, entre las bocas y su margen de rasterización. Esta franja es una hipótesis para el centro del jugador. La trayectoria y las celdas propuestas quedan dentro de B01.

| Prueba | Oeste a este | Este a oeste |
|---|---:|---:|
| Primer avance limitado en la entrega, X local | 23,347 m | 27,889 m |
| Tramos enlazados en la copia, sobre vía | 48,759 m | 48,759 m |
| Pasos de hasta 5 cm | 978 | 978 |
| Mayor cambio de cota por paso | 2,38 mm | 2,38 mm |
| Error al llegar | 0 m | 0 m |

Desde (25, 320) el jugador queda bloqueado a 35 cm tanto hacia el norte como hacia el sur. La prueba comprueba la marcha por el eje y estos dos límites laterales. Abrir únicamente la rejilla permitiría atravesar las paredes visibles. Quedan pendientes el perfil interior, las jambas y los anchos y alturas de ambas bocas, así como la validación interactiva de una futura corrección.
