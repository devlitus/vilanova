# Centrevila · Huecos de la máscara en T1911 y T2008

**29 de diciembre de 2026.** El ensayo desde la Vila hasta el carrer de la Bomba (T1911) tiene respaldo en polígonos peatonales para todos los pasos que la máscara dejó sin clasificar. En el recorrido hacia el carrer de Josep Llanza (T2008) quedan **19 intervalos que suman 14,047 m por sentido** sin cobertura en las geometrías y anchuras ensayadas. Las dos líneas completas quedan dentro del perímetro de B01 y a 1,90 m o más de los ejes restringidos. La prueba se refiere a los trazados de ensayo de `norte_b01.mjs --todos`. El juego y las plazas se han mantenido intactos.

## Origen común y llegada a T1911

En cada ruta, los 0,60 m al salir de la Vila y los 0,65 m al regresar están íntegramente dentro de la relación peatonal 8487914, incluido el control del anillo interior. El generador de la máscara lee vías individuales de `centro.osm` y omite esa relación multipoligonal. La diferencia de 5 cm procede de clasificar cada paso por su punto final.

En T1911 los otros dos huecos, de 8,75 y 0,75 m, quedan dentro del área peatonal de la Plaça de Sant Antoni, vía 161462401, en ambos sentidos. El área figura en el extracto territorial de OpenStreetMap y falta en el recorte de `centro.osm` que usa la máscara. El eje de servicio 98110933 del carrer de la Bomba mantiene la restricción `access=destination`. La prueba no cambia ese permiso ni acredita las condiciones reales de paso.

## Límite sur y llegada a T2008

La máscara central de Explora tiene 3.601 filas de 25 cm y empieza en Y = −250 m. En el hueco del sur, los 1.913 finales de paso de ida y los 1.912 de vuelta consultan filas negativas. La falta de datos de pavimento se contabiliza como hueco. Para la colisión, `explora/src/rutas.js` usa otra rejilla al sur, con celdas de 50 cm. Los recorridos no registraron colisiones.

| Respaldo cartográfico del hueco sur, sin doble conteo | Ida (m) | Vuelta (m) |
| --- | ---: | ---: |
| Área peatonal de Rambla Principal, vía 680786862 | 17,747 | 17,697 |
| Bandas de ejes peatonales, incluida la acera y el cruce de l’Havana | 62,570 | 62,570 |
| Banda del eje residencial de Josep Llanza, acceso estimado | 1,285 | 1,285 |
| Fuera de las anteriores | 14,047 | 14,047 |
| **Longitud del hueco sur** | **95,650** | **95,600** |

Las cifras se redondean por separado. Se aplicó la mitad del ancho de `global/datos/red.geojson` a cada lado de los ejes recortados de [la red B01](Red-B01.md), excluyendo los restringidos. Los anchos de 2,10 m de las vías 680994106 y 679009877 de l’Havana son estimaciones por tipo. Los 20 m de Rambla Principal (49455836) y los 3 m de Josep Llanza (98003525) proceden de etiquetas OSM. Las bandas representan una aproximación y no demuestran la existencia de una acera continua.

El mayor intervalo pendiente mide 2,738 m y se encuentra entre los metros 439,281 y 442,019 de la ida. Conviene contrastar primero esa conexión entre Rambla Principal y l’Havana, después los tramos restantes y la llegada a Josep Llanza. Falta comprobar la superficie y los anchos libres reales. El programa imprime los 19 intervalos para ambos sentidos.

## Repetición

En la raíz del proyecto, ejecutar `node trabajo/norte_b01.mjs --todos` para regenerar el registro local y luego `python -X utf8 trabajo/huecos_viales_b01.py`. El [control](../trabajo/huecos_viales_b01.py) reconstruye las líneas de cada hueco conservando todos los giros y contrasta los dos sentidos en las coordenadas del juego.

Fuentes locales de [OpenStreetMap y sus colaboradores, ODbL](https://www.openstreetmap.org/copyright). El extracto `global/fuentes/ejes.json` es del 19 de diciembre de 2026. En `app/proyecto/geodatos/centro.osm`, sin fecha de extracción en su cabecera, la relación de la Vila consta en versión 7 del 22 de diciembre de 2024.
