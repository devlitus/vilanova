# Centrevila · Rodeo del Bulevar Diana en Blender

**29 de diciembre de 2026 · T2009 · Blender 5.3.1.** El paseo de escritorio admite el [rodeo de Explora por Col·legi](Diana-B01.md) con sus 14 vértices originales. Desde las inmediaciones de la boca de Escolapis se llegó hasta la de Rambla Principal y se volvió sin reiniciar la posición. Fueron **252,200 m en 5.618 pasos sin colisiones**. Los tres tramos restringidos 699239568-01, -02 y -03 siguen sin recorrido íntegro en el [balance de escritorio](Marcha-escritorio-B01.md).

## Ensayo de marcha

| Recorrido | Ida (m) | Vuelta (m) | Pasos por sentido | Ida y vuelta continuas (m) | Colisiones |
|---|---:|---:|---:|---:|---:|
| Entre los cruces N6566237597 y N6566237593 | 112,078 | 112,078 | 2.496 | 224,156 | 0 |
| Entre las dos paradas exteriores | 126,100 | 126,100 | 2.809 | 252,200 | 0 |

El recorrido largo incluye el corto. Se probaron ambos sentidos por separado y después el regreso continuo en cada recorrido. El error final fue inferior a 10⁻⁸ m en los seis ensayos. Los dos tramos de Escolapis conservan la clasificación de acceso estimado. El rodeo evita el interior de la galería, etiquetado para clientes en el [extracto cartográfico](Diana-B01.md#entradas-y-condiciones-de-acceso).

## Suelo y entradas

En cada uno de los 13 segmentos se trazaron rayos en la dirección de marcha a 0,45, 1,35 y 1,60 m de altura. Los 39 quedaron libres. Otros 509 rayos verticales, separados como máximo 25 cm sobre el trazado, encontraron suelo a Z 0,022 m con redondeo al milímetro. Hubo 107 impactos en Escolapis, 226 en Col·legi y 176 en la Rambla. El suelo plano del modelo no acredita la rasante real ni la anchura disponible.

| Parada exterior | Distancia al nodo de entrada | Distancia a la pared en dirección al nodo | Cara de `Edifici r9716705` |
|---|---:|---:|---:|
| Escolapis · N4296383300 | 0,528 m | 0,390 m | 2205 |
| Rambla Principal · N4347011401 | 0,625 m | 0,629 m | 216 |

Los rayos hacia las entradas chocaron con la fachada a las tres alturas. En los ejes originales, el avance desde los cruces se detuvo a 0,454 m del nodo de Escolapis y a 0,494 m del de la Rambla tras deslizarse junto a los obstáculos. Los cuatro intentos que partían de un nodo de entrada encontraron ocupada la celda inicial. Se mantuvieron intactas las paredes y la rejilla.

## Repetición

Con los datos locales de [Diana en Explora](Diana-B01.md#reproducción), ejecutar el [control de escritorio](../trabajo/diana_escritorio_b01.py) desde la raíz en PowerShell.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup -Y 'Vilanova - Paseo.blend' --python-exit-code 1 -P trabajo/diana_escritorio_b01.py
```

El ensayo lee `explora/pruebas/diana-b01.json` y `tramos-b01.json` de la misma carpeta. Usa el controlador interno y el [método de marcha de escritorio](Marcha-escritorio-B01.md#método-y-repetición), con W simulada y pasos de hasta 4,5 cm. El registro queda en `explora/pruebas/diana-escritorio-b01.json`. La prueba se realizó en segundo plano, sin guardar la escena. Quedan pendientes el recorrido visual desde el lanzador y el contraste de los accesos sobre el terreno.
