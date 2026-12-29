# Centrevila · Guía de los trece lotes

**28 de diciembre de 2026.** La opción «Ruta a pie» de los trece lotes de Explora utiliza el perímetro de B01 cuando el jugador parte del interior del barrio. La búsqueda comprueba el paso entre celdas, conserva el punto de destino exacto y toma en cuenta que el controlador aplica primero el movimiento horizontal y después el vertical. Se mantienen los obstáculos originales y el aviso de llegada a menos de 3 m.

El cambio solo se aplica a los puntos de lote seleccionados en el menú **B**. Los locales, las plazas, el acceso directo a Caputxins y los orígenes exteriores conservan su cálculo anterior. El paseo central y las escenas de Blender no cambian.

## Control de la corrección

En la [prueba inicial](Itinerarios-B01.md#rutas-propuestas-por-explora) cinco propuestas salían del barrio y siete tenían recortes de movimiento al recorrer sus segmentos a pasos de 5 cm. En tres casos la línea terminaba en el punto más cercano de la rejilla, a 17–23 cm del destino. El [ensayo de esquinas](Recortes-B01.md) separa las causas de los recortes.

En Chrome, las trece rutas desde la Vila sumaron 4.540,67 m de ida. El controlador completó las trece vueltas siguiendo las líneas en sentido inverso sin recolocar al jugador. La prueba independiente con `node trabajo/verificar_guia_b01.mjs` cubrió siete tamaños de paso y el recálculo de la guía.

| Incidencia en los 13 destinos | Antes | Tras la corrección |
| --- | ---: | ---: |
| Trayectoria fuera de B01 | 5 | 0 |
| Recorte al caminar a pasos de 5 cm | 7 | 0 |
| Extremo desplazado respecto al destino | 3 | 0 |

Al abrir directamente Explorar.html, seleccionar cada lote y pulsar W tras el cierre del menú, la distancia indicada bajó entre 3 y 4 m en las 13 salidas. Esta prueba solo cubre el inicio de la marcha. El recorrido completo se verificó con el controlador instrumentado.

El control de perímetro se refiere al límite del atlas. La celda libre indica por dónde se puede caminar en el juego. No acredita permiso de paso, condición de acera ni accesibilidad física. La ruta sigue siendo una ayuda para el recorrido virtual. Siguen pendientes los accesos reales y los tramos con barreras.

## Reproducción en una copia local

Se requieren el atlas, las fuentes locales de Explora, sus datos y las dependencias de la aplicación web. No se distribuyen en este informe las coordenadas del perímetro ni los paquetes compilados.

1. Ejecutar `node trabajo/perimetro_b01.mjs` para regenerar el anillo local de B01.
2. Ejecutar `node trabajo/compilar_guia_b01.mjs` para preparar la versión de prueba sin modificar el lanzador.
3. Ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --candidata --interior`. La prueba pulsa los trece botones y recorre las líneas devueltas por el juego compilado.
4. Ejecutar `node trabajo/compilar_guia_b01.mjs --instalar` para aplicar el paquete comprobado en la copia de trabajo. Se conserva la versión previa en una carpeta local identificada por su hash en `explora/pruebas/`.
5. Repetir `node app/proyecto/pruebas/marcha-chrome-b01.mjs --interior --lotes` y `node app/proyecto/pruebas/salidas-b01.mjs`. Esta última prueba abre directamente el HTML de trabajo, sin interceptar el código ni sustituir el reloj.
