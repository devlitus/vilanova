# Centrevila · El muro junto a Hospital

**30 de diciembre de 2026.** El punto donde el trazado del muro se acerca más a la finca no coincide con el extremo del eje de Hospital. Se mantiene la malla de 52 m mientras se comprueba la cara del muro a nivel de calle. Ver el [visor local de las tres capas](../explora/pruebas/Hospital-B01.html). Los fondos se conservan únicamente en el proyecto local.

## Qué se puede comprobar en las imágenes

La [ortofoto territorial del ICGC](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Geoinformacio-en-linia-Geoserveis/WMS-Ortoimatges/WMS-Ortofoto-Territorial) muestra una hilera de coches en el borde suroeste de la calzada en 2020. En 2025 ese frente queda más despejado y se aprecia la esquina del edificio y el acceso de Hospital. La franja verde y el camino claro del otro lado de la calzada aparecen en ambas tomas. Las cubiertas, las sombras y la perspectiva de las fachadas impiden aislar la cara interior del muro en el punto estrecho.

En el [plano topográfico 1:1.000](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Geoinformacio-en-linia-Geoserveis/WMS-Topografics/WMS-Cartografia-topografica-11000) se distingue el encuentro de Hospital con el borde edificado. Su fecha de levantamiento no se ha establecido. Los fondos se usan para situar las mediciones de las capas vectoriales, sin inferir cotas ni anchuras a partir de píxeles.

## Dos separaciones en planta

| Punto del visor | Longitud desde el inicio del muro en el modelo | Separación | Elementos comparados |
| --- | ---: | ---: | --- |
| A | 67,73 m | 0,492 m | Línea del muro 801981620 y extremo del eje 151043673 de Hospital |
| B | 65,26 m | 1,057 m | Línea del muro y esquina de la huella catastral 3151601CF9635S, Sant Josep 16 |

Ambos puntos quedan en la parte que no se modeló. El mínimo B se calculó sobre toda la prolongación mediante la distancia más corta entre la línea y el polígono. Se empleó la proyección local del atlas, como en el [control inicial](Contraste-B01.md). La línea de [OpenStreetMap](https://www.openstreetmap.org/way/801981620) y la huella del [Catastro](https://www.catastro.hacienda.gob.es/webinspire/) no incluyen los salientes ni el espesor libre a la altura de una persona. La distancia B no autoriza a interpretar el hueco como un paso de 1,06 m. Una sección acotada o una medición en B y en la salida de Hospital permitiría contrastar ambos encuentros.

## Reproducción del visor

Guardar en `explora/pruebas/` las respuestas PNG de las siguientes consultas al ICGC. Las ortofotos se solicitan a 0,10 m por píxel de pantalla. Ese tamaño no mejora la resolución de la fuente.

- [hospital-2020.png](https://geoserveis.icgc.cat/servei/catalunya/orto-territorial/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ortofoto_color_2020&STYLES=&FORMAT=image/png&CRS=EPSG:25831&BBOX=393003,4564952,393053,4565002&WIDTH=500&HEIGHT=500)
- [hospital-2025.png](https://geoserveis.icgc.cat/servei/catalunya/orto-territorial/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ortofoto_color_2025&STYLES=&FORMAT=image/png&CRS=EPSG:25831&BBOX=393003,4564952,393053,4565002&WIDTH=500&HEIGHT=500)
- [hospital-lineas.png](https://geoserveis.icgc.cat/icc_ct1m/wms/service?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=V21_PL,V22_PL,V21_LN,V22_LN&STYLES=&FORMAT=image/png&SRS=EPSG:25831&BBOX=392990,4564939,393066,4565015&WIDTH=512&HEIGHT=512)

Ejecutar `python trabajo/hospital_b01.py` desde la raíz con los extractos locales. La [plantilla](../trabajo/visor_hospital_b01.html) mantiene fijos el centro, la orientación y la escala al alternar las capas. Desactivar los trazados permite inspeccionar las imágenes originales.
