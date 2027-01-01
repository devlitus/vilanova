# Centrevila · Direcciones del catálogo histórico

**Revisión del 31 de diciembre de 2026.** El [contraste de las trece fichas sin coincidencia](Catalogo-revisado-B01.md) sitúa cinco en Centrevila y ocho fuera del ámbito. Junto con la separación del Foment y Casa Cabanyes, la selección histórica suma ahora 51 fichas y 54 fincas candidatas en el barrio. Se conservan abajo los cálculos iniciales.

27 de diciembre de 2026. Se cotejó una selección de **59 fichas arquitectónicas** del [Pla especial i catàleg del patrimoni històric-artístic i natural de Vilanova i la Geltrú](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf) con las direcciones del atlas. La copia escaneada muestra los códigos A-1 a A-137. Esta selección usa las vías y portales legibles susceptibles de corresponder a B01. Se debe consultar también el catálogo municipal vigente, revisar los cambios de numeración y localizar los inmuebles sin portal. La fecha es la del cotejo.

El [script de contraste](../trabajo/patrimonio_b01.py) conserva los sufijos y busca los extremos de cada intervalo por separado. De 75 consultas de portal, 49 tienen una coincidencia en B01, ocho solo fuera del barrio y 18 carecen de coincidencia exacta. Los candidatos de B01 corresponden a **46 fichas y 48 fincas distintas**. Los resultados detallados se guardan en la copia local en `explora/pruebas/patrimonio-b01.csv`.

- Las fichas A-19 y A-74 coinciden en el número 1 de la Plaça de les Cols. El [contraste de Cols](#cols-1-y-santa-madrona-1) separa las dos fincas.
- A-51, en Vila 12, coincide con la excepción sin frente modular de Casa Olivella. Verificar la pieza singular y su entrada.
- A-68 y A-78 ofrecen candidatos con dos y seis frentes respectivamente. El número de frentes no demuestra fidelidad de la fachada ni accesibilidad.
- No se asignó automáticamente finca de B01 a las fichas A-31, 42, 55, 58, 62, 64, 66, 67, 71, 76, 77, 90 y 91. No interpretar un fallo de coincidencia como ausencia de edificio.

La revisión patrimonial queda abierta. Además de resolver los casos anteriores, se necesitan vistas fechadas para verificar a pie silueta, huecos, materiales y acceso de cada exterior.

## A-68 · Identificación de la Casa de la Vila

El [índice histórico, página 5](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=5) y la [ficha de Pobles de Catalunya con fotografía de 2006](https://www.poblesdecatalunya.cat/element.php?e=777) sitúan la Casa de la Vila en el número 7. El [directorio del Ayuntamiento](https://www.vilanova.cat/directori/detall?id=9086) indica el 8. El atlas local tiene el 7 y carece del 8. Se conservan las dos numeraciones con su fuente para evitar atribuir la puerta de atención al punto catastral. Consulta del 27 de diciembre de 2026.

El [contraste en planta](../trabajo/ayuntamiento_b01.py) identifica el cuerpo municipal de la escena con la finca del 7. De los 473,17 m² proyectados del cuerpo, 472,68 m² coinciden con esa finca, el 99,90 % del cuerpo y el 99,71 % de la huella catastral. Se compararon las proyecciones de los triángulos de origen con las 953 huellas de B01 en coordenadas locales. El cálculo usa EPSG 25831, la matriz inversa del atlas y una rejilla de 1 mm al unir los triángulos. La precisión de cálculo no indica exactitud topográfica.

La pieza «Ajuntament · fachada y reloj» se trata aparte. Solo 0,30 m² de sus 70,57 m² proyectados coinciden con la finca. Los dos módulos genéricos miran hacia el lado opuesto a la plaza. La captura 40 del [primer ensayo](Accesos-B01.md#vistas-a-pie-de-calle) apuntaba hacia un módulo desde el otro lado del edificio. Esa oclusión no demuestra que falte la fachada principal.

Desde la posición inicial de la Vila (−3, 9), en primera persona, se ven los arcos de la planta baja, el cuerpo central destacado, el balcón corrido y el reloj. El pórtico y la organización del volumen central concuerdan con la descripción histórica. Quedan por cotejar el detalle ornamental, la posición de las puertas y la continuidad bajo los arcos. No se modificaron las piezas ni las direcciones.

## Cuatro exteriores en Chrome

El 27 de diciembre de 2026 se revisaron las [nuevas posiciones de observación](Observacion-B01.md). Tras generar los datos con `node trabajo/vistas_b01.mjs`, ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --observacion`. Chrome repitió las ocho marchas con el controlador compilado, iniciando cada sentido por separado. Coincidieron con Node los pasos, distancias y saltos máximos. No hubo colisiones. Las diez capturas locales de 960 × 540 en `explora/pruebas/chrome-b01/vista-*.jpg` colocan la cámara en los puntos de observación, con una segunda vista hacia arriba y dos vistas desde la Vila. No son grabaciones de la marcha.

| Ficha | Contraste del exterior con el juego |
| --- | --- |
| A-23 · Casa Freixedes | La [ficha de Sant Antoni 13 con fotografías de 2017](https://www.poblesdecatalunya.cat/element.php?e=808) describe huecos de arco rebajado y ménsulas esculpidas. En el módulo elegido se ven tres arcos de apariencia semicircular, un balcón corrido y soportes rectos. Desde aquí no se distingue la torre. Revisar la esquina y los demás frentes antes de concluir si falta. |
| A-47 · Casa del Capellà de l’Hospital | El [índice histórico, página 4](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=4) acredita la dirección en Sant Josep 14. Se ven un toldo listado, un portal con arco y dos pares de balcones. Falta una referencia visual fechada que permita verificar estos elementos. |
| A-68 · Casa de la Vila | La vista modular desde el carrer del Col·legi repite el esquema de escaparate con toldo y portal de A-47. La pieza municipal con reloj se observa desde la plaza. Verificar por separado la trasera y el acceso principal. |
| A-72 · Casa Bolet | La [ficha de Pàdua 14](https://vilanova.blog/wp-content/uploads/2024/01/la-Vilanova-esclavista.pdf#page=54) destaca una pequeña tribuna. Se aprecia el arco del portal y el vuelo del balcón. La perspectiva a 1,72 m del frente impide verificar la tribuna. Buscar una vista oblicua dentro de B01. |

El cambio de punto de vista ha despejado los cuatro encuadres de planta baja. La marcha hasta una posición libre y la presencia de una puerta dibujada no acreditan un paso público.

## Cubiertas de las 48 fincas candidatas · 31 de diciembre de 2026

El [control de cubiertas](../trabajo/cubiertas_patrimonio_b01.py) reprodujo los recuentos y las medianas disponibles de las 216 partes sobre rasante de las 48 fincas. Otras cinco partes tienen cero plantas. El control usa 14.967 centros de celda de la hoja local mds21 del [ICGC](https://geoserveis.icgc.cat/servei/catalunya/elevacions-territorial/wms?SERVICE=WMS&REQUEST=GetCapabilities), ciclo 2021–2023. Es la misma fuente del generador. El resultado mide lo que se pierde al asignar una altura uniforme a cada cuerpo. Las piezas singulares superpuestas en el juego necesitan revisión aparte.

De los 67 cuerpos estimados por plantas, 56 tienen alguna muestra al menos 4 m por encima de su plano. Al excluir la franja de un metro junto al perímetro de cada cuerpo, 36 conservan esa diferencia y 16 se quedan sin muestra interior. El detalle se genera en `explora/pruebas/cubiertas-patrimonio-b01.csv`.

Para localizar posibles remates se aplicó una segunda prueba más exigente. Se comparó cada celda con el **plano más alto de toda la finca** y se agruparon por lados las celdas que lo superaban en al menos 4 m. Estos son los seis grupos de cuatro o más centros. El umbral es un criterio de búsqueda. Con 3 m aparecen 13 grupos y con 5 m quedan cuatro.

| Ficha y dirección candidata | Centros | Diferencia máxima aproximada | Lectura |
|---|---:|---:|---|
| A-18 · Llarga 1 | 12 | 5,31 m | El recorte divide un grupo de 60 centros. [Contraste de Can Font](#can-font-en-llarga-1). |
| A-19 · Cols 1 | 26 | 5,31 m | La revisión excluye A-74 de esta finca. |
| A-23 · Sant Antoni 13 | 12 | 8,07 m | Recupera el [mirador de Freixedes](Singulares-B01.md). La cifra usa el ráster calibrado. El perfil directo del servicio da 7,96 m. |
| A-40 · Rambla Principal 65 | 139 | 7,93 m | Afecta a una superficie amplia de la cubierta. |
| A-48 · Cotxes 7 | 7 | 5,56 m | Revisar junto con el límite de Cotxes 6. |
| A-53 · Cotxes 6 | 15 | 5,56 m | El grupo alcanza tres cuerpos. |

La torre de [Casa Nin](https://www.poblesdecatalunya.cat/element.php?e=772) ilustra el límite del método. La [descripción de 2020](https://joandalmaujuscafresa.blogspot.com/2020/01/casa-nin-portal-den-nin-den-negrell-nin.html) distingue una torre a cuatro aguas, laterales inclinados y una azotea plana sobre el portal. Una torre ya representada por un cuerpo alto puede pasar el filtro sin que se haya reproducido su forma. En A-25, los cuerpos 5 y 6 presentan diferencias interiores de 9,31 y 7,95 m de mediana. Solo se conservó la fachada en la [demolición de principios de los noventa](https://joandalmaujuscafresa.blogspot.com/2023/05/casa-antoni-miro-i-pascual-vilanova-i.html). El alzado antiguo no resuelve la cubierta actual.

### A-40 · Perfil de Rambla Principal 65

El [catálogo histórico](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf) identifica aquí Casa Ramon Tomàs, Cal Peruano. La [descripción de septiembre de 2026](https://joandalmaujuscafresa.blogspot.com/2026/09/casa-ramon-tomas-cal-peruano-vilanova-i.html) documenta la ampliación de 1995–1996 y describe buhardilla, tejado a dos aguas y caja de escalera saliente.

La discrepancia afecta a **las 134 celdas del cuerpo 2**, incluidas las 92 situadas al menos a un metro del contorno. El generador descartó la mediana de 17,449 m porque, al restar la base de 1,288 m, resultaban 16,161 m de altura. Su límite para tres plantas es 14,25 m. Aplicó 9,75 m de altura y dejó la cubierta a Z 11,038 m, **6,411 m por debajo de la mediana**.

El 31 de diciembre de 2026 se consultó la [capa de edificios del ICGC](https://geoserveis.icgc.cat/servei/catalunya/elevacions-territorial/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetFeatureInfo&LAYERS=model-elevacions-terreny-edificis-catalunya-lidar-1m-2021-2023&QUERY_LAYERS=model-elevacions-terreny-edificis-catalunya-lidar-1m-2021-2023&CRS=EPSG:25831&BBOX=392000,4563900,394000,4565900&WIDTH=2000&HEIGHT=2000&STYLES=&FORMAT=image/tiff&INFO_FORMAT=application/json&I=1195&J=1633) en Y 4564266,5 m. Para repetir el perfil, cambiar I por 1189, 1192, 1195, 1198, 1201 y 1204. Se restan 14,10 m para comparar con la tabla de alturas.

| X en EPSG 25831 (m) | Cuerpo | ICGC (m) | Z local (m) | Diferencia con el plano (m) |
|---:|---:|---:|---:|---:|
| 393189,5 | 2 | 31,034 | 16,934 | 5,896 |
| 393192,5 | 2 | 31,854 | 17,754 | 6,716 |
| 393195,5 | 2 | 32,340 | 18,240 | 7,202 |
| 393198,5 | 2 | 31,482 | 17,382 | 6,344 |
| 393201,5 | 2 | 30,584 | 16,484 | 5,446 |
| 393204,5 | 3 | 23,212 | 9,112 | 4,413 |

Los cinco primeros puntos muestran un ascenso y un descenso compatibles con los dos faldones. El sexto cae en el cuerpo oriental más bajo. La sección no fija por sí sola el eje de la cumbrera ni la situación de la escalera. Corregir todo el inmueble con un único plano borraría el desnivel entre cuerpos.

### Cotxes 6 y 7 · Dos torres distintas

El [catálogo histórico, página 4](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=4) asigna A-53 a Ramona i Maynés en el 6 y A-48 a Sales i Vidal en el 7. El 31 de diciembre de 2026 se contrastaron dos cuerpos de cuatro plantas cuyas alturas se estimaron por número de pisos. Cada uno contiene diez centros de celda de la malla de edificios del ICGC de 2021–2023. El [control de los veinte puntos](../trabajo/cotxes_cubiertas_b01.py) consulta GetFeatureInfo en EPSG 25831 y resta 14,10 m para comparar las cotas con el conjunto territorial.

| Portal y cuerpo candidato | Huella | Z asignada | Z mediana directa | Diferencia | Centros más de 4 m sobre su plano |
|---|---:|---:|---:|---:|---:|
| 6 · 3246302CF9634N_part11 | 9,53 m² | 16,834 m | 27,439 m | +10,605 m | 10 de 10 |
| 7 · 3246301CF9634N_part2 | 10,37 m² | 17,158 m | 24,342 m | +7,184 m | 7 de 10 |

Los centroides distan 14,19 m. El cuerpo del 6 queda a 8,73 m de la huella construida del 7 y el del 7 a 1,31 m de la del 6. El control anterior agrupaba puntos sobre el plano más alto de la finca. Esta tabla compara solo los centros dentro de cada cuerpo con su propio plano. En ambos, la mediana menos la base supera el máximo de 18,50 m que acepta el generador para cuatro plantas. De ahí que recurriera a la misma altura de 12,85 m para ambos.

- **Cotxes 6.** [PatrimoniVNG](https://www.patrimonivng.cat/patrimoni/casa-ramona-i-maynes-o-de-les-columnes-trencades) describe una torre con cubierta de pabellón sobre un tejado a dos aguas. La [foto de octubre de 2015](https://commons.wikimedia.org/wiki/File:312_Can_Ramona_i_Mayn%C3%A9s%2C_pl._dels_Cotxes_6_%28Vilanova_i_la_Geltr%C3%BA%29%2C_botiga_i_tribuna.jpg) identifica el número bajo la tribuna. Ocho centros se sitúan entre Z 27,24 y 27,93 m y los dos del sureste quedan por debajo de 23 m.
- **Cotxes 7.** Las vistas de [2012](https://commons.wikimedia.org/wiki/File:Can_Sales_i_Vidal_de_Vilanova_i_la_Geltr%C3%BA.JPG) y [2015](https://commons.wikimedia.org/wiki/File:308_Can_Sales_i_Vidal%2C_pl._dels_Cotxes_7_%28Vilanova_i_la_Geltr%C3%BA%29.jpg) muestran el cuerpo salmón con balaustrada clara hacia el lado del 6. La [descripción de 2023](https://joandalmaujuscafresa.blogspot.com/2023/06/casa-sales-i-vidal-o-casa-dandreu-mila.html) distingue cubierta plana perimetral en U y centro a dos aguas. Dos centros consecutivos en Y 4564496,5 m dan Z 4,295 y 4,261 m, cercanas a la base. Se conservan en el cálculo. La ortofoto del ICGC de 2025 no basta para atribuir esos dos valores a un hueco real.

Las diferencias son medibles en el modelo territorial. La asociación de cada torre a la huella concreta sigue siendo una hipótesis. Las medianas no determinan la cota exacta de coronación ni la pendiente de los faldones. No se modificaron las escenas ni se integró la plaza.

### Cols 1 y Santa Madrona 1

**31 de diciembre de 2026.** El catálogo escaneado indica Cols 1–3 para Casa Cabanyes en la [página 3](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=3) y Cols 1 para el Foment en la [página 5](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=5). Al buscar literalmente esas direcciones se asignaba el mismo edificio a las dos fichas.

- **A-19 · Casa Cabanyes.** [PatrimoniVNG](https://www.patrimonivng.cat/patrimoni/can-cabanyes) identifica la esquina con Comerç y la torre sobre la escalera. El [Ayuntamiento](https://www.vilanova.cat/doc/doc_50824145_1.pdf#page=1) sitúa el portal principal en Comerç. El atlas vincula Cols 1 a `3249519CF9634N`, con dos frentes por cada lado de la esquina. Cols 3 sigue como dependencia histórica separada. No se toma la llegada a Cols 1 como prueba del portal principal.
- **A-74 · Foment Vilanoví.** El [directorio municipal](https://www.vilanova.cat/directori/detall?id=2552) indica Santa Madrona 1. El atlas asigna esa entrada y Cols 10B a `3348101CF9634N`. [La Vilanova esclavista, página 103](https://vilanova.blog/wp-content/uploads/2024/01/la-Vilanova-esclavista.pdf#page=103), identifica Cols 10 y documenta la desaparición de la torre antigua. Se conserva el sufijo B del atlas y se usa Santa Madrona 1 para la aproximación.

El nuevo cruce contiene 49 fincas distintas en las mismas 46 fichas con candidato. Ejecutar `python trabajo/patrimonio_b01.py` y `python trabajo/cubiertas_patrimonio_b01.py --revisado`. El segundo control reproduce 15.574 muestras de 228 cuerpos, incluidos los doce del Foment. Se mantienen los seis grupos del filtro de 4 m. Los resultados sin la opción corresponden al contraste literal de 48 fincas.

Las **26 celdas elevadas pertenecen a la finca de Cabanyes**. Diecinueve centros se sitúan en el cuerpo 1 y siete en el 2. Su centro medio en EPSG 25831 es E 393164,31 y N 4564694,96 m. En el cuerpo 1, de 17,65 m², la mediana de la malla es Z 27,565 m frente a los 19,774 m asignados. La diferencia de 7,791 m con su propio plano supera la diferencia de 5,311 m con el plano más alto de la finca. Esta concentración es compatible con la torre descrita. Sus dimensiones exactas quedan pendientes.

### Can Font en Llarga 1

**31 de diciembre de 2026.** La [descripción de Can Font de junio de 2023](https://joandalmaujuscafresa.blogspot.com/2023/06/can-font-vilanova-i-la-geltru-el-garraf.html?m=0) identifica una azotea plana con un mirador sobre la escalera. En la [vista del 1 de septiembre de 2012](https://commons.wikimedia.org/wiki/File:Can_Font_%28Vilanova_i_la_Geltr%C3%BA%29_-_1.jpg) la torre alta de la derecha pertenece al conjunto del Pont del Nin. Los óculos y el frente de ladrillo de Can Font se distinguen en la [vista del 9 de marzo de 2019](https://commons.wikimedia.org/wiki/File:034_Can_Font%2C_pl._Llarga_1_%28Vilanova_i_la_Geltr%C3%BA%29.jpg). Las [ortofotos del ICGC](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Geoinformacio-en-linia-Geoserveis/WMS-Ortoimatges/WMS-Ortofoto-Territorial) de 2020 y 2025 muestran dos formas cuadrangulares contiguas en el interior de la manzana. La posición aparente de sus bordes cambia entre vuelos.

El [control de la huella](../trabajo/font_b01.py) compara el cuerpo `3349806CF9634N_part1` con los polígonos de Catastro INSPIRE BU 08308. El contorno del atlas coincide con el original a menos de 1 mm de diferencia numérica. Se busca la misma agrupación de celdas que supera en 4 m el plano Z 22,254 m, partiendo de E 393241,5 y N 4564736,5 en EPSG 25831.

| Alcance de la búsqueda | Centros conectados por lados |
|---|---:|
| Solo dentro de la huella | 12 |
| Sin cortar la malla en el límite de la finca | 60 |
| De esos 60, dentro de Can Font | 17 |
| Dentro de otros cuerpos del archivo BU | 0 |
| Sin cuerpo asignado en ese archivo | 43 |

La continuidad por fuera del entrante conecta cinco centros adicionales de la misma finca. Solo uno de los doce iniciales está a un metro o más del contorno. El recorte oculta la mayor parte del grupo. No se puede atribuir esa superficie completa al mirador ni a la casa colindante. Quedan pendientes el levantamiento del interior de la manzana y la posición exacta del mirador.
