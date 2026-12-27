# Centrevila · Recursos del paseo de escritorio

**27 de diciembre de 2026 · Blender 5.3.1, compilación 6dba84d904e6.** Ninguno de los cuatro lanzadores de la raíz acredita la entrega completa de B01. Comparten la rejilla central y la colección «08 · Fachadas estimadas». Las ampliaciones de Centre i Mar añaden recursos del litoral y la estación.

## Prueba de carga

Desde la raíz se ejecutó el Blender indicado en cada lanzador con `--background --factory-startup -Y "<escena>" --python-exit-code 1 -P <controlador>`. Las cuatro ejecuciones terminaron con código 0, sin archivos externos ausentes en las rutas de Blender. El controlador de cada escena aceptó todas las posiciones de destino con su función `free`. Esto comprueba el punto inicial de cada destino. La continuidad del recorrido requiere otra prueba.

| Lanzador de la raíz | Escena, tras «Vilanova - » | Controlador | Objetos en escena | Bibliotecas | Destinos libres |
| --- | --- | --- | ---: | ---: | ---: |
| Pasear.cmd | Paseo.blend | `trabajo/iniciar.py` | 1.268 | 0 | 6/6 |
| Pasear Mar.cmd | Centre i Mar.blend | `mar/taller/pasear_mar.py` | 2.577 | 1 | 10/10 |
| Pasear Mar 02.cmd | Centre i Mar 02.blend | `enlaces/paseo02.py` | 2.599 | 9 | 18/18 |
| Pasear Mar 03.cmd | Centre i Mar 03.blend | `enlaces/paseo03.py` | 2.600 | 10 | 20/20 |

Se contó `bpy.context.scene.objects`. El [diagnóstico inicial](Estado-del-juego.md) cuenta todos los objetos de `bpy.data.objects`, incluidos los de las bibliotecas. El paseo central ejecuta el texto interno `Pasear.py`. Mar adapta ese texto, enlaza el faro y lee `pasos.bin` y `cotas.bin` de `mar/datos`. Mar 02 y 03 leen `enlaces/mapa02.npz` y enlazan nueve edificios. Mar 03 añade `Estacio bus i taxi.blend` y 63 obstáculos de `carrers/obstacles.json`.

## Contraste con B01

Ninguna escena enlaza las bibliotecas `fachadas/Centrevila.blend` (25 mallas), `fachadas/Mobiliari.blend` (3), `locales/Locals.blend` (8) o `locales/Circol.blend` (26). Se compararon las mallas cargadas antes de consultar esas bibliotecas con las 62 de referencia. No hubo coincidencias de nombre ni de huella SHA-256 de las coordenadas de vértices y los índices de vértice de los bucles en orden original. La prueba no detecta copias modificadas o fusionadas.

En las cuatro escenas, la rejilla `Mapa` descomprimida coincide con `trabajo/walk.bin` (SHA-256 `ac1ddd6a35334abcd87d9d4097e0e41629296e4561e6daa1c20ff38e65e3d1ec`). Se cruzaron sus 1.229.568 puntos libres con los polígonos B01 de `atlas/datos/lotes.geojson`, proyectados a EPSG 25831 y convertidos a coordenadas locales mediante `origin` e `inv` de `atlas.json`. Hay 651.645 puntos interiores repartidos por ocho lotes. T1810, T1911, T1912, T2008 y T2012 quedan fuera del recorte central de 500 × 500 m. El recorte abarca el 61,27 % de la superficie de B01, incluidas las zonas ocupadas por edificios. Este porcentaje no mide calles verificadas. La rejilla marítima se evalúa aparte y persiste el corte de las nueve filas del borde sur central.

## Alcance visual

Se generaron seis vistas locales de las plazas con el controlador central y Workbench a 960 × 540 en `explora/pruebas/lanzadores/escritorio-centro-1.png` a `-6.png`. Equipo con GeForce RTX 4070 y controlador 621.47. El primer render tardó 4,55 s y los demás entre 0,31 y 0,35 s cada uno. El [ensayo desde Pasear.cmd](Inicio-CMD-B01.md) confirmó el inicio y la ampliación del mapa con eventos simulados. Quedan pendientes el teclado físico y la marcha por todo B01. Se midió después la [fluidez en seis plazas](Fluidez-B01.md). No se guardaron cambios en las escenas.
