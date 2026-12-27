# Centrevila · Contraste de las 66 incidencias de B01

**27 de diciembre de 2026.** El [registro de pendientes](../explora/Pendientes-B01.csv) coincide por identificador, estado, lugar, lote, acción y fuente con los 66 casos abiertos del [dictamen de 83 casos](../explora/Dictamen-B01.csv). Las copias locales permiten comprobar medidas y descartar asignaciones erróneas. **Ninguna de las 66 incidencias tiene evidencia suficiente para cambiar el modelo o cerrar su revisión de campo.** Los umbrales de la Vila se revisan aparte en el [acta](Verificacion-Centrevila.md).

## Muro del Camí del Mas de l’Artís

El muro `801981620` mide **52,00 m** en la malla exportada. Su eje queda como mínimo a **1,26 m** de los ejes de calle. La [auditoría](../fachadas/Auditoria-muros.csv) registra tres tramos y 71,05 m en total. Al prolongar el tercero 19,05 m en línea recta, la distancia mínima al encuentro con Hospital baja a 0,495 m, por debajo de los 0,69 m que exige [encuentros.py](../explora/taller/encuentros.py). Este primer cálculo extrapolaba el último tramo. La comprobación siguiente recupera la geometría original. Esa distancia al eje tampoco mide la anchura transitable. Conservar el corte hasta medir el extremo, los accesos y el paso libre en calle.

Para repetir la medición, decodificar el paquete Base64 y gzip de `explora/datos/barrio.js` según `taller/paquete.py`. En las bandas de color `ad9982`, tomar los puntos medios de los lados cortos y descontar 4 cm de solape por extremo. La polilínea obtenida en XY local pasa por (−147,9001, 491,1127), (−160,7195, 504,2068), (−180,4893, 523,7980) y (−184,7981, 527,7439). Calcular la distancia mínima a las líneas con nombre de `explora/datos/ejes.json`. La copia local carece de `explora/taller/cache/b01-026.osm` para cotejar el extremo original.

### Comprobación de la línea original · 27 de diciembre de 2026

El [muro de OpenStreetMap](https://www.openstreetmap.org/way/801981620) conserva su versión 1 del 9 de mayo de 2020. En el [extracto con los cuatro nodos](https://api.openstreetmap.org/api/0.6/way/801981620/full), el extremo final corresponde al nodo 5762102005. Se proyectó la polilínea completa de 71,055 m al sistema local. Su distancia mínima al eje de Hospital es de **0,492 m** según la geometría de la red 151043673 y **0,495 m** con el eje redondeado de Explora. El punto de máxima proximidad se sitúa antes del extremo. Los dos resultados provienen de cartografía de OpenStreetMap, no de mediciones independientes en calle.

El [control reproducible](../trabajo/huellas_b01.py) lee la respuesta XML local en `explora/pruebas/muro-801981620.osm` y guarda los puntos más próximos en `separacion-muro-b01.json`. La distancia entre ejes queda por debajo del umbral de generación de 0,69 m. El ancho de 4,5 m de Hospital se asignó por tipo de calle. Falta medir la cara del muro, el paso libre y los accesos antes de prolongar la malla de 52 m.

## 26 cuerpos catastrales

Los 26 figuran con cero plantas en el atlas. Suman **596,37 m²**. Al recalcular superficie, distancia al eje y mediana de altura con **474 muestras**, coinciden las 26 filas de la [auditoría](../fachadas/Auditoria-cuerpos.csv) a la precisión publicada. En 14 casos, `centro.osm` permite reproducir también el porcentaje de solape de la huella. Para los otros 12 se consultaron las once geometrías adicionales del servicio público de [OpenStreetMap](https://www.openstreetmap.org/copyright) el 27 de diciembre de 2026. Dos cuerpos comparten una misma geometría.

El [contraste de huellas](../trabajo/huellas_b01.py) reprodujo los 26 porcentajes de solape de la auditoría con precisión de una décima y todos los valores registrados de plantas. El mínimo fue del 98,9 %. Las 24 geometrías OSM carecen de etiquetas `min_height` y `building:min_level`. El solape de cubiertas no permite decidir si la planta baja está abierta al peatón. No se modificaron las colisiones.

El control obtiene los identificadores de `fachadas/Auditoria-cuerpos.csv` y usa `centro.osm` más los ficheros locales `explora/pruebas/cuerpo-ID.osm` para los identificadores ausentes. Se conserva la fecha de cada geometría en `contraste-huellas-b01.csv`. El XML por vía se consulta en `https://api.openstreetmap.org/api/0.6/way/ID/full`, sustituyendo ID por el número de la vía.

| Casos | Evidencia necesaria antes de modificar el paso |
| ---: | --- |
| 8 | La mediana es inferior a 2,50 m. Confirmar si existe volumen sobre el terreno. |
| 10 | Cubierta baja. Comprobar si se trata de un porche, un voladizo o un recinto cerrado. |
| 4 | Entre una y tres muestras interiores. Obtener una sección de cubierta de mayor resolución. |
| 2 | Aigua 19. Documentar el patio y la continuidad del paso bajo cubierta. |
| 1 | Josep Llanza 11. Verificar el lindero donde el solape es del 98,9 %. |
| 1 | Soler i Carbonell 18. Comprobar la planta baja. La mediana de 17,075 m y las seis plantas de OSM no aclaran si hay paso bajo el edificio. |

Para reproducir el cálculo, cruzar `Cuerpo` con `id` de `atlas/datos/cuerpos.geojson` y la referencia con `atlas/datos/edificios.csv`. Proyectar a EPSG:25831 y aplicar el origen y la matriz inversa de `atlas.json` para medir en el plano local. En coordenadas UTM, muestrear centros de píxel de 1 m a más de 25 cm del borde interior. Calibrar el primer canal de cada TIFF de `global/fuentes/mds*` con los cinco primeros pares de su JSON. Restar el terreno interpolado bilinealmente de `global/taller/cache/nivel.npy` más 14,1 m y tomar la mediana, según [auditoria026.py](../explora/taller/auditoria026.py).

## 39 ubicaciones comerciales

Los 39 identificadores constan en [pendientes de locales](../locales/pendientes.csv) y en `app/proyecto/geodatos/centro.osm`. Coinciden los nombres y direcciones al unir calle y número, que en 12 filas ya viene incluido en la calle. Ninguno figura por ese identificador entre los 302 destinos activos. **21 de los 39 nodos tienen como tramo más próximo uno ocupado**, incluidos 14 conflictos explícitos, cuatro casos de galería, dos quioscos y un conflicto adicional.

- **Rambla Principal 59**. El nodo `11020624519` se proyecta sobre el 61, ocupado por `11020624530`. El 59 corresponde a otra finca, también ocupada por `11020624528`. Verificar los dos escaparates antes de sustituir o compartir un frente.
- **Rambla Principal 33**. La dirección del nodo `11020624525` coincide con la finca `3246014CF9634N`, con un único tramo libre. El 31 es otra finca, ocupada por `11020624529`. Es posible distinguir los dos portales en el atlas. Falta confirmar el comercio y su entrada con una fuente fechada.
- **Galerías y quioscos**. Los cinco nodos de Col·legi 29 tienen como frente más cercano otra finca. La finca real del 29 carece de frente modular. Los cinco de Rambla 55 coinciden con la finca. Solicitar planos de unidades y accesos de ambas galerías. Los dos quioscos requieren huella y orientación independientes.

Para repetir el cruce, transformar los nodos de [OpenStreetMap](https://www.openstreetmap.org/copyright) al plano local. Medir su distancia al segmento de cada frente de `explora/datos/frentes.json` con centro a menos de 45 m en cada eje, normal `(dx,dy)` y ancho `w`. Elegir el primero con distancia mínima redondeada al centímetro según [revision027.py](../explora/taller/revision027.py). Se reproducen las 39 referencias, lotes y distancias. Comprobar la ocupación por `(ref,x,y)` en `explora/datos/negocios.js` y la numeración en `atlas/datos/direcciones.csv`. Las fechas de edición de los nodos van de agosto de 2019 a noviembre de 2025 y no acreditan actividad actual.
## Directorio comercial · 27 de diciembre de 2026

Se cruzaron las 39 propuestas con el extracto local de [OpenStreetMap](https://www.openstreetmap.org/copyright) y diez categorías del [directorio del Ayuntamiento](https://www.vilanova.cat/directori/llistat_per_tema?id_tema=3270) consultadas en la fecha del informe. Cada fila del control local conserva la última edición del nodo OSM, que no equivale a la fecha de apertura del comercio. Las descargas municipales no indican cuándo se revisó cada escaparate.

El [control](../trabajo/comercios_b01.py) compara el nombre normalizado y el portal anterior al sufijo de planta baja. Sobre 1.457 filas con 1.347 identificadores municipales distintos obtuvo 11 coincidencias de nombre y portal, cuatro nombres asociados a otros portales y 24 sin nombre exacto. No encontrar un nombre en esta selección no demuestra que haya cerrado.

- En Col·legi 29 las fichas [45486](https://www.vilanova.cat/directori/detall?id=45486), [49681](https://www.vilanova.cat/directori/detall?id=49681), [44391](https://www.vilanova.cat/directori/detall?id=44391) y [43403](https://www.vilanova.cat/directori/detall?id=43403) distinguen las unidades 01, 02, 06 y 12 de planta baja. El portal común no sitúa cada escaparate.
- En la Rambla, las fichas [49456](https://www.vilanova.cat/directori/detall?id=49456) y [50794](https://www.vilanova.cat/directori/detall?id=50794) apuntan a 55 y 61 donde las propuestas indicaban 57 y 59. Las coincidencias de nombre para los nodos 6615896129 y 11020532207 tampoco corroboran sus direcciones propuestas. Puede haber varias sucursales.

Para reproducir el control local, usar los CSV municipales de `directori/llistat_per_tema_csv?id_tema=` con los códigos 3274, 3426, 3466, 3316, 3299, 3271, 3501, 3488, 3323 y 3415. Se guardó en `explora/pruebas/directori-categories.json` una lista de filas con categoría, identificador, nombre y dirección. El detalle por nodo queda en `explora/pruebas/comercios-b01.csv`. Siguen abiertos el contraste visual y los frentes compartidos. No se asignó ningún comercio nuevo.
