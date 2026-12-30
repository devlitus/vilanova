# Centrevila · Cubiertas de Freixedes y tribuna de Bolet

**27 de diciembre de 2026.** El modelo de Casa Freixedes tiene un volumen elevado hacia el carrer del Montserrat. El contraste del 31 de diciembre sitúa el mirador en una parte de ese volumen y el borde del contiguo. En Casa Bolet, el frente de Pàdua lleva un balcón abierto y **carece de la tribuna acristalada** que se buscaba en la [revisión de exteriores](Patrimonio-B01.md). Los resultados se refieren a los dos candidatos del atlas y a la versión local de Explora.

## A-23 · Casa Freixedes, Sant Antoni 13

En la finca de Freixedes hay tres cuerpos en ambas versiones. Las cotas Z son locales a cada modelo. Solo se pueden comparar directamente los desniveles dentro de cada columna.

| Cuerpo | Huella local | Plantas | Altura asignada | Z de cubierta en Blender B01 | Z de cubierta en Explora |
|---|---:|---:|---:|---:|---:|
| 1 · Sant Antoni | 80,24 m² | 4 | 14,126 m | 21,748 m | 18,692 m |
| 2 · Sant Pere | 124,90 m² | 4 | 14,295 m | 21,748 m | 18,689 m |
| 3 · Montserrat | 33,60 m² | 5 | 15,950 m | 23,541 m | 20,469 m |

El tercer cuerpo tiene cubierta horizontal y sobresale entre 1,778 y 1,781 m en Explora. Su huella queda a 7,54 m del frente de Sant Antoni. En la esquina con Montserrat, la cubierta corresponde al cuerpo 1. Los cinco frentes se reparten entre Sant Pere (F02), Montserrat (F02, F05 y F02) y Sant Antoni (F03). El F05 del cuerpo alto mide 2,98 m de ancho y repite el tipo comercial entre medianeras.

El registro local `global/datos/alturas.csv` toma las dos cubiertas inferiores del LiDAR. Para la tercera usa una estimación por plantas, de 3,10 m por planta más 0,45 m. La mediana de 33 muestras de superficie fue Z 24,530 m, 0,989 m por encima de la cubierta asignada en Blender. Esa diferencia por sí sola no acredita una torre.

### Mirador de Freixedes · 31 de diciembre de 2026

**El cuerpo 3 representa una cubierta elevada, pero su plano horizontal deja fuera el remate de la torre.** El punto más alto del perfil consultado queda 7,962 m por encima de ese plano en la referencia vertical local de Blender. Elevar los 33,60 m² por igual trasladaría el error al resto de la cubierta.

En la [galería de Albert Esteves](https://www.poblesdecatalunya.cat/element.php?e=808), la primera fotografía de 2017 (052699) muestra dos caras con dos huecos estrechos de medio punto en cada una, un óculo sobre cada pareja y una moldura bajo los huecos. El mirador sobresale detrás de la balaustrada. La toma de 2006 (VNG147) ya muestra el mismo cuerpo. La 052693 sitúa el portal de madera del número 13 y las ménsulas talladas. Las [vistas de la esquina de Montserrat](https://commons.wikimedia.org/wiki/Category:Can_Freixedes) permiten distinguir el mirador del volumen bajo posterior. La [descripción de junio de 2023](https://joandalmaujuscafresa.blogspot.com/2023/06/casa-freixedes-o-casa-segimon-vilanova.html) identifica la prolongación de la caja de escalera, de planta cuadrada y cubierta de pabellón. En las ortofotos del ICGC de 2020 y 2025 el desplazamiento aparente de las cubiertas impide calcar su posición sobre la parcela.

El [servicio de elevaciones del ICGC](https://geoserveis.icgc.cat/servei/catalunya/elevacions-territorial/wms?SERVICE=WMS&REQUEST=GetCapabilities) proporciona el modelo de terreno y edificios de 2021–2023. Se comprobaron siete puntos con GetFeatureInfo a **X 393196,5 m** en EPSG 25831. La última columna resta los 14,10 m empleados por el conjunto territorial.

| Y (m) | Cuerpo | Cota ICGC (m) | Z local (m) |
|---:|---:|---:|---:|
| 4564754,5 | 1 | 35,809 | 21,709 |
| 4564750,5 | 1 | 45,363 | 31,263 |
| 4564749,5 | 3 | 45,425 | 31,325 |
| 4564748,5 | 3 | 45,603 | 31,503 |
| 4564747,5 | 3 | 45,271 | 31,171 |
| 4564746,5 | 3 | 38,553 | 24,453 |
| 4564740,5 | 2 | 35,539 | 21,439 |

En la hoja local `mds21`, los mismos doce centros superan tanto 41 como 44 m. Forman tres columnas entre X 393195,5 y 393197,5 y cuatro filas entre Y 4564747,5 y 4564750,5. Nueve caen en el cuerpo 3 y tres en el 1. La cuadrícula de 1 m permite localizar la concentración, pero sus bordes no definen la planta exacta del mirador. Los milímetros indican el redondeo del cálculo, sin implicar esa precisión en la obra.

El [control reproducible](../trabajo/freixedes_b01.py) explica también por qué se perdió el remate. El rango intercuartílico de las 33 muestras del cuerpo 3 es 6,575 m. Supera el límite de 3,75 m del generador para cinco plantas, que aplicó la estimación por plantas. La mediana también habría ocultado la torre. Para corregirla hay que separar el mirador del resto de la cubierta y comprobar sus dimensiones. No se modificaron las escenas ni el juego.

## A-72 · Casa Bolet, Pàdua 14

La finca de Bolet tiene cinco cuerpos. El único frente modular da a Pàdua, mide 11,09 m y corresponde al cuerpo 4, de tres plantas y 95,98 m². El cuerpo 5, de cuatro plantas y 19,33 m², queda a 4,38 m de esa línea. Está retirado hacia el interior de la finca.

La [referencia histórica recogida en el acta](https://vilanova.blog/wp-content/uploads/2024/01/la-Vilanova-esclavista.pdf#page=54) menciona una pequeña tribuna. Se midió el vuelo máximo de los triángulos por material en las dos plantas altas. Las distancias parten de la línea de anclaje, con los 7,7 cm de desplazamiento y la escala de profundidad del 83 % que usa Explora en `explora/src/barrio.js`.

| Módulo | Vidrio | Reflejo | Hierro |
|---|---:|---:|---:|
| Bolet · F03 principal | 18,3 cm | 18,6 cm | 71,1 cm |
| Bolet · F03 piso superior | 18,3 cm | 18,6 cm | 63,6 cm |
| Control · F01 principal con tribunas | 72,9 cm | 73,5 cm | 79,6 cm |

En F03 el vidrio queda detrás de la barandilla. El borde de la losa del principal alcanza 75,8 cm. El generador local `explora/taller/fachadas.py` construye el balcón corrido de F03 mediante `rail` y reserva los miradores cerrados de `bay` para F01. Un marco o una moldura saliente no acredita una tribuna. Antes de modelar la de Bolet hay que contrastar su posición, anchura, vuelo y materiales con una vista oblicua fechada.

## Comprobación reproducible

Con la [tabla de candidatos](Patrimonio-B01.md) generada, ejecutar `python trabajo/singulares_b01.py` desde la raíz con Blender 5.3. La variable `BLENDER_EXE` permite indicar otra ruta. El [script](../trabajo/singulares_b01.py) abre en segundo plano `global/zonas/B01.blend` y `fachadas/Centrevila.blend`. Guarda la evidencia local en `explora/pruebas/singulares-b01.json`. No guarda escenas ni modifica el juego.

1. Se localizaron los ocho cuerpos de Catastro mediante el atributo por cara de la escena B01 y el índice de alturas. En `barrio.js` de datos se asignaron los triángulos horizontales por su centro y se contrastó cada cubierta completa con la huella del atlas. La mayor diferencia simétrica de superficie de las 16 comparaciones fue inferior a 0,0012 m². Es una comprobación de correspondencia digital.
2. Se compararon los vértices e índices de las 25 piezas de Blender con `explora/datos/tipos.js`. Los índices coinciden y las coordenadas difieren menos de 0,01 mm. La selección de módulos procede de `frentes.json`. Ninguna de las dos referencias tiene una sustitución comercial en `negocios.js`.
3. Las alturas del conjunto territorial usan la referencia de 14,10 m y Explora vuelve a apoyar los cuerpos sobre su propio terreno. Las dos versiones comparten fuentes. La coincidencia entre ellas deja pendiente el contraste independiente del exterior real.
