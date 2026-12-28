# Centrevila · Límites, bolardos y alternativas a pie

**27 de diciembre de 2026.** El registro de los 13 lotes identifica 89 cortes del perímetro, 70 pasos internos, dos bolardos y 34 tramos con restricciones de acceso. Hay **dos rodeos candidatos entre los mismos extremos** de un tramo restringido. En los 32 restantes falta acreditar una alternativa. La clasificación procede de [la red de B01](Red-B01.md) y la [simulación de marcha de Explora](Marcha-B01.md).

## Límites

Los 89 cortes exteriores quedan pendientes de comprobar desde el otro lado cuando se incorpore el barrio correspondiente. En el lado B01 hay 32 ejes peatonales directos, uno peatonal con desvío, 51 de acceso estimado y cinco restringidos.

De los 70 pasos internos, 65 tienen dos ramales admisibles con un extremo común. En 64 ambos recorridos son directos. El paso T2009–T2010 por la vía 692619589 requiere desvíos en ambos ramales. Queda por ensayar cada enlace de forma continua desde los lanzadores. Los otros cinco necesitan revisión específica.

| Lotes | Vía OSM | Motivo |
|---|---|---|
| T1911–T2011 | 98110933 | Acceso a destino en la Bomba. |
| T2010–T2011 | 151053248 | Acceso a destino en Mossèn Cots. |
| T1909–T1910 | 158019143 | [Cruce de Lleida y dos pasos laterales comprobados en Chrome](Bolardos-B01.md). Acceso estimado. |
| T2011–T2111 | 802728495 | El ramal de Sant Antoni en T2011 queda bloqueado bajo el edificio. |
| T2010–T2110 | 704378459 | El ramal de T2010 solo admite aproximación. Revisar el giro ensayado en [Cotxes y Santa Eulàlia](Encuentros-B01.md). |

El controlador permite recorrer los dos tramos adyacentes a cada bolardo en ambos sentidos. Al excluir el bolardo, el grafo no une los extremos opuestos. En Lleida (N6093975978) quedan en componentes separadas. En Mossèn Cots (N6534464202) un extremo carece de enlace admisible. Falta medir el paso libre y comprobar la representación de ambas barreras. El extracto de barreras tiene cobertura parcial.

## Alternativas a los 34 tramos restringidos

| Tramo | Extremos | Rodeo candidato por sentido |
|---|---|---|
| B01-T2010-275225644-01 · Jardí | N1140773711 a N6534429641 | 98,472 m por Vapor y Teatre. Tres tramos tienen acceso estimado. |
| B01-T2011-151053248-02 · Mossèn Cots | N6534464204 a N5777318140 | 29,951 m por la escalera 609995122 y el paso 609995125. Requiere salvar peldaños. |

En 28 casos algún extremo carece de enlace admisible. En otros cuatro, los extremos pertenecen a componentes separadas del grafo. Son los tramos 02 y 03 de la vía 98110933 en T1911 y 01 y 02 de la vía 1132011953 en T2012. Las etiquetas generales de acceso requieren contrastar su aplicación a peatones.

Además se agruparon tramos restringidos consecutivos cuando su nodo común solo tiene dos ramales. De las 11 cadenas de varios tramos, siete admiten un rodeo entre extremos exteriores. **En Bulevar Diana** se pueden enlazar N6566237597 y N6566237593 por Escolapis, Col·legi y Rambla Principal en 112,078 m. El recorrido incluye dos tramos estimados y un desvío local. Los accesos intermedios de la galería siguen sin resolver. Estas siete propuestas se contabilizan aparte.

## Método y reproducción

Ejecutar `python trabajo/barreras_b01.py` desde la raíz después de generar [la red](Red-B01.md) y [las pruebas de marcha](Marcha-B01.md). Se utilizan los extractos locales de [OpenStreetMap y sus colaboradores](https://www.openstreetmap.org/copyright), con ejes del 19 de diciembre de 2026 y barreras de `centro.osm` sin fecha de extracción.

El [script](../trabajo/barreras_b01.py) coteja los 1.404 extremos de los 702 tramos con los 596 nodos. Para aceptar un eje o su desvío exige los dos extremos originales libres, llegada a cada uno en el sentido correspondiente y cero colisiones. Excluye aproximaciones, tramos restringidos y tramos que tocan un bolardo. Busca primero el camino más corto entre los 367 ejes peatonales admisibles. Si falla, amplía la búsqueda a 661 ejes contando los de acceso estimado. Comprueba las secuencias en ambos sentidos. Una segunda búsqueda por anchura confirmó la conectividad de los 47 casos de tramos, cadenas y bolardos.

La evidencia local queda en `explora/pruebas/`. Los identificadores de cada ruta aparecen en orden de marcha. Las distancias se miden sobre las polilíneas locales ensayadas, incluidos los desvíos. El ensayo siguiente comprueba la continuidad de las propuestas en la simulación. Quedan pendientes la comprobación en calle y el permiso efectivo de paso.

| Archivo | Contenido |
|---|---|
| `limites-b01.csv` | 161 nodos con posición, lotes, tramos, acceso, resultado de marcha y revisión pendiente. |
| `restricciones-b01.csv` | 34 tramos con sus extremos, etiqueta, marcha, alternativa y motivo cuando falta. |
| `rodeos-cadenas-b01.csv` | 11 cadenas con extremos exteriores y alternativas. |
| `rodeos-bolardos-b01.csv` | Dos comprobaciones entre los extremos opuestos de los tramos adyacentes a cada bolardo. |

## Marcha continua por enlaces y rodeos

El [ensayo de continuidad](../trabajo/continuidad_b01.mjs) reproduce las rutas con `walk` y la rejilla de Explora. Concatena los ejes o sus desvíos por los extremos exactos, sin recolocar al jugador al cambiar de tramo. Prueba cada sentido desde su extremo y exige posiciones libres, pasos de hasta 5 cm sin recortes por colisión y cotas finitas.

| Prueba | Itinerarios | Metros acumulados de ida y vuelta | Mayor cambio de cota por paso |
| --- | ---: | ---: | ---: |
| Enlaces de lote candidatos | 65 | 6.225,18 | 9,43 mm |
| Alternativas a tramos individuales | 2 | 256,85 | 3,57 mm |
| Alternativas a cadenas | 7 | 2.270,91 | 3,09 mm |

Se completaron los 148 recorridos simulados. Las distancias incluyen segmentos compartidos. Las siete cadenas conectan sus extremos exteriores y no justifican dar por accesibles los puntos intermedios. Para repetir el control, ejecutar `node trabajo/continuidad_b01.mjs` después del script de barreras. Los resultados desglosados quedan en `explora/pruebas/continuidad-b01.json`.

## Continuidad en el juego compilado

El 27 de diciembre de 2026 se reprodujeron en Chrome los 65 enlaces, dos alternativas individuales y siete rodeos de cadenas. Ejecutar `node trabajo/continuidad_b01.mjs` y después `node app/proyecto/pruebas/marcha-chrome-b01.mjs --continuidad`. El primer script conserva los vértices ensayados en el registro local. El segundo comprueba cada sentido en el controlador compilado de Explora. Los 148 trayectos terminaron sin colisiones y coincidieron con Node en pasos, distancias y máximos cambios de cota. Se acumularon 175.306 pasos y 8.752,93 m, con tramos repetidos.

El rodeo exterior de Diana se comprobó también en primera persona con W, giro automático y tiempo de simulación controlado. Se recorrieron 112,078 m y 626 fotogramas por sentido. Las capturas locales `diana-ida.jpg` y `diana-vuelta.jpg` en `explora/pruebas/chrome-b01/` confirman las llegadas a Rambla Principal y Carrer dels Escolapis. El control comprueba el rodeo del juego. La posibilidad de atravesar la galería sigue pendiente de verificación.
