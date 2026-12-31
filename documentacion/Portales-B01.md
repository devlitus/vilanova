# Centrevila · Portales de las fincas patrimoniales

**31 de diciembre de 2026.** El [ensayo revisado del Foment](Accesos-B01.md#revisión-del-foment) mantiene 41 posiciones de entrada y ocho de parcela. Santa Madrona 1 aporta una quinta coincidencia única en los tres radios. El [nodo 4295458515](https://www.openstreetmap.org/node/4295458515) queda a 1,368 m de Catastro y a 1,760 m del destino virtual. A 5 m pasan de 21 a 22 los casos de entrada con candidato único.

## Cruce histórico

**29 de diciembre de 2026.** De las 49 consultas de [accesos](Accesos-B01.md) con finca en Centrevila, Catastro identifica 41 posiciones de entrada (`Entrance`) y ocho de parcela (`Parcel`). Solo cuatro consultas tienen una única entrada de OpenStreetMap con la misma vía y número en los tres radios de búsqueda. Conviene empezar por esas cuatro en la revisión de campo.

| Ficha | Dirección | Nodo OSM | Distancia a la posición catastral | Distancia a la llegada del juego |
|---|---|---|---:|---:|
| A-19 | Plaça de les Cols 3 | [4296384671](https://www.openstreetmap.org/node/4296384671) | 1,73 m | 1,62 m |
| A-34 | Rambla Principal 7 | [4295450958](https://www.openstreetmap.org/node/4295450958) | 1,03 m | 1,49 m |
| A-52 | Plaça dels Cotxes 3 | [2024570828](https://www.openstreetmap.org/node/2024570828) | 1,98 m | 1,75 m |
| A-78 | Sant Gervasi 41 | [2741043701](https://www.openstreetmap.org/node/2741043701) | 1,96 m | 2,08 m |

Las distancias son rectas en planta. No indican que el jugador pueda cubrir el último metro. Los registros pueden compartir fuentes. La coincidencia cartográfica no acredita anchura, permiso de paso, estado del umbral ni puerta visible.

## Incertidumbre del cruce

| Radio desde Catastro | Entrance sin candidato | Con uno | Con varios | Parcel con algún candidato |
|---|---:|---:|---:|---:|
| 2 m | 36 | 4 | 1 | 0 |
| 5 m | 19 | 21 | 1 | 0 |
| 10 m | 15 | 22 | 4 | 1 |

Los radios son tolerancias de búsqueda para comparar resultados. No representan la precisión declarada de los datos. Quince puntos catastrales caen fuera del rectángulo de descarga de `centro.osm`. El extracto conserva algunos nodos exteriores, entre ellos el candidato de A-61. La falta de coincidencia no prueba que falte una entrada.

- **A-52 y A-73.** El último eje del juego es Santa Eulàlia y Sant Joan, respectivamente. Conviene comprobar la orientación de los accesos hacia Cotxes 3 y Pàdua 18. El [nodo de Pàdua](https://www.openstreetmap.org/node/4295458329) queda a 2,17 m de la posición catastral y a 1,53 m del destino virtual.
- **A-51, Casa Olivella.** Para Vila 12 aparecen [una entrada principal](https://www.openstreetmap.org/node/4540449791) a 2,66 m y [otra entrada](https://www.openstreetmap.org/node/4296384654) a 8,23 m de la posición catastral. En la copia local sus últimas ediciones son del 31 de agosto de 2019 y del 2 de julio de 2023. A-32 en Rambla 4 y A-40 también pasan de una a dos coincidencias al ampliar de 5 a 10 m.
- **A-56.** Caputxins 7 tiene tres nodos compatibles a menos de 1,15 m. Elegir el más cercano no resuelve cuál sirve a la finca.
- **A-19 y A-74.** Las consultas para Cols 1 comparten referencia y candidato a 7,95 m. La revisión de diciembre separa las dos fincas. Cols 3 figura por separado en la tabla.
- **A-72.** Pàdua 14B no coincide con 14. El [nodo del 14](https://www.openstreetmap.org/node/4295458325) dista 6,01 m del punto catastral y 18,16 m del destino virtual. Revisar la llegada antes de ajustar la ruta.
- **A-25, A-49, A-50, A-54, A-65, A-68, A-69 y A-75.** Catastro marca parcela. Evitar el uso de esas posiciones como puerta, incluso en la Casa de la Vila. Solo A-75 tiene una entrada de la misma dirección a menos de 10 m.

## Reproducción

Ejecutar `python -B trabajo/portales_b01.py` en la raíz con los datos locales. El [control](../trabajo/portales_b01.py) toma las 49 consultas de 48 fincas de `explora/pruebas/accesos-b01.csv`. Vincula la vía, el número y la referencia de `atlas/datos/direcciones.csv` con la referencia, el número y las coordenadas E/N exactas del GML de `atlas/fuentes/AD08308.zip`. Los metadatos de Catastro indican el 21 de agosto de 2026.

El programa proyecta a EPSG 25831 los nodos de [OpenStreetMap y sus colaboradores](https://www.openstreetmap.org/copyright) con etiqueta `entrance` de `app/proyecto/geodatos/centro.osm`. Exige tipo y nombre de vía normalizados y número completo. Mantiene sufijos e intervalos. Para comparar con la llegada virtual aplica el origen y la matriz inversa del atlas. Conserva los candidatos, las fechas de edición y las distancias sin redondear en `explora/pruebas/portales-b01.json`, solo en local.
