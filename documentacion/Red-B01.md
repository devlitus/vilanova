# Centrevila · Tramos y cruces por lote

El 27 de diciembre de 2026 se identificaron **702 tramos de eje** en los 13 lotes, con 13.031,252 m en EPSG 25831. Esta longitud incluye calzadas, pasos y ejes paralelos. La clasificación sirve para elegir las pruebas de marcha. Las condiciones reales de acceso siguen pendientes de contraste.

## Recuento

| Lote | Peatonal | Estimado | Restringido | Cruces de 3 o más ramales | Pasos entre lotes | Perímetro B01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B01-T1810 | 16 | 11 | 0 | 10 | 5 | 8 |
| B01-T1909 | 16 | 11 | 0 | 10 | 6 | 7 |
| B01-T1910 | 79 | 74 | 0 | 54 | 20 | 16 |
| B01-T1911 | 4 | 6 | 5 | 3 | 5 | 10 |
| B01-T1912 | 0 | 1 | 0 | 0 | 1 | 1 |
| B01-T2008 | 3 | 1 | 0 | 1 | 3 | 2 |
| B01-T2009 | 28 | 12 | 10 | 11 | 13 | 10 |
| B01-T2010 | 103 | 50 | 10 | 44 | 33 | 3 |
| B01-T2011 | 54 | 77 | 6 | 37 | 23 | 10 |
| B01-T2012 | 2 | 11 | 3 | 6 | 6 | 4 |
| B01-T2109 | 27 | 23 | 0 | 15 | 8 | 7 |
| B01-T2110 | 35 | 16 | 0 | 17 | 13 | 6 |
| B01-T2111 | 2 | 6 | 0 | 1 | 4 | 5 |
| **Total sin duplicados** | **369** | **299** | **34** | **209** | **70** | **89** |

Cada paso interno figura en los dos lotes. Los 596 nodos únicos comprenden los 209 cruces, 70 pasos internos, 89 cortes del perímetro, 62 enlaces entre dos vías, 156 contactos con áreas peatonales clasificados aparte, dos bolardos, un cierre de anillo y siete extremos sin continuidad identificada. La columna de áreas del fichero de nodos conserva también los contactos que coinciden con un cruce. Falta comprobar la continuidad exterior y los itinerarios alternativos.

## Fuentes y diferencias

Se usaron los lotes de `atlas/datos/lotes.geojson`, el inventario de [la versión de trabajo](Verificacion-Centrevila.md) y los extractos locales de [OpenStreetMap y sus colaboradores, ODbL](https://www.openstreetmap.org/copyright). La base de `global/fuentes/ejes.json` está fechada el 19 de diciembre de 2026 a las 09:38 UTC. El archivo `app/proyecto/geodatos/centro.osm` aporta las áreas originales y las etiquetas de barrera disponibles en su recorte. Su cabecera carece de fecha de extracción.

- De las 355 vías y superficies del juego, 263 ejes tienen longitud interior, 43 solo tocan el barrio por su ancho y 49 son áreas. Las 331 relaciones de eje con lote producen 694 tramos. Se conservaron aparte las 69 relaciones de área y 62 de borde.
- El cruce completo de `global/datos/red.geojson` con los lotes añadió ocho tramos en T2008 y T2009. Los ejes 98003525, 679009877, 679009878 y 680994106 corresponden a Josep Llanza y l’Havana. Suman 87,240 m y faltan en la tabla del juego. Hay que comprobar su representación.
- El contraste de `ejes.json` identificó otras 18 áreas peatonales y tres corredores interiores de nivel 0 que faltan en ambas tablas de ejes y juego. Se registran por separado hasta verificar el espacio y el permiso de paso.

## Criterios de prueba

Se dividió cada eje en nodos OSM compartidos, contactos con áreas, barreras conocidas y límites de lote. El cruce visual de líneas por sí solo no conecta vías. Se conservaron 43 fragmentos inferiores a un metro, incluido uno de unos 2 mm. Proceden del recorte o de nodos cercanos y requieren cautela al compararlos con una rejilla de 25 cm.

Ningún eje tiene una etiqueta explícita `foot`. La categoría peatonal agrupa `footway`, `pedestrian` y `steps` sin restricción detectada. El acceso estimado requiere localizar un itinerario a pie, especialmente en calzadas y carriles bici. La categoría restringida señala `access=destination` (27), `customers` (3), `psv` (2), `private` (1) y `no` (1). Debe comprobarse qué restricciones alcanzan al peatón antes de imponer barreras. Los bolardos N6093975978 y N6534464202 figuran en T1909 y T2011. La cobertura de barreras es parcial.

## Reproducción local

Ejecutar desde la raíz con los extractos y la carpeta de trabajo recuperados.

```powershell
python trabajo/inventario_red_b01.py
python trabajo/tramos_b01.py
```

En `explora/pruebas/`, `tramos-b01.json` contiene el identificador de lote, vía y ordinal, el acceso y la polilínea local de cada tramo. La conversión sigue `trazado.py` mediante `(UTM - origin) @ inv` del atlas. `detalle-tramos-b01.csv` conserva la fuente, longitud, nombre y etiquetas. `nodos-b01.csv` relaciona cada nodo con sus tramos. El prefijo N identifica un nodo OSM y L un corte por coordenadas locales. `contactos-b01.csv` y `contraste-b01.csv` recogen las áreas y bordes originales y las diferencias adicionales, respectivamente.

El control comprobó la unicidad de identificadores, las 1.404 incidencias de extremos, las longitudes por vía frente al recorte completo y las 462 relaciones del inventario previo. La prueba de marcha se evalúa por separado.

## Diferencias de perímetro

El 29 de diciembre de 2026 se compararon las líneas completas de los 702 ejes y sus 25 alternativas con dos límites en las coordenadas del juego. El primero procede del anillo B01 del atlas usado por la guía de Explora. El segundo se obtiene proyectando y uniendo los trece lotes GeoJSON empleados para recortar las calles. La distancia de Hausdorff discreta entre ambos contornos es de 0,559 mm en el modelo.

| Límite | Ejes con alguna porción exterior | Mayor distancia de un extremo al polígono | Alternativas con porción exterior |
| --- | ---: | ---: | ---: |
| Anillo del atlas | 47 | 0,534 mm | 1 |
| Unión de lotes | 41 | 0,000562 mm | 1 |

La porción exterior más larga de un eje alcanza 37,75 mm medidos a lo largo de la línea. Su longitud depende del ángulo de corte. Las 727 líneas están completamente cubiertas al ampliar cada contorno 1 mm para diagnóstico. No se aplicó ese margen al juego ni se cambiaron los recortes. Estas magnitudes explican discrepancias numéricas de borde y no describen la precisión física de la cartografía.

La única alternativa con un extremo exterior es Santa Eulàlia, en T2110. Para reproducir el control con los datos locales, ejecutar `node trabajo/perimetro_b01.mjs` y `python trabajo/limites_tramos_b01.py`. El segundo comando comprueba también la cobertura estricta de una variante de ensayo que comienza 1 cm más adentro.
