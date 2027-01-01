# B01 · El Bulevar Diana y el rodeo por Col·legi

**27 de diciembre de 2026 · T2009.** En Explora los 51,398 m entre las dos entradas de la galería están bloqueados. Se puede llegar a menos de 65 cm de cada entrada por fuera, con un rodeo de **126,100 m por sentido**. La prueba mantiene las colisiones de la entrega. Los tres tramos originales siguen [sin recorrido íntegro](Marcha-B01.md).

## Entradas y condiciones de acceso

**Comprobación del 1 de enero de 2027.** El [directorio del Ayuntamiento](https://www.vilanova.cat/directori/detall?id=43338) sitúa un local de la galería en Rambla Principal 55, bajos 02. La ficha recoge el horario comercial de ese establecimiento. No especifica la disponibilidad de un paso público hacia Escolapis. Se conserva el rodeo exterior por Col·legi.

En el extracto local de [OpenStreetMap](https://www.openstreetmap.org/copyright), la [vía 699239568](https://www.openstreetmap.org/way/699239568) figura como corredor interior bajo un edificio y de acceso para clientes. Su edición en `centro.osm` es del 14 de enero de 2023. Los nodos de entrada están fechados el 23 de junio de 2019.

| Entrada según el extracto | Nodo | X local (m) | Y local (m) |
| --- | --- | ---: | ---: |
| Carrer dels Escolapis, 12 | [4296383300](https://www.openstreetmap.org/node/4296383300) | −8,821 | −87,458 |
| Rambla Principal, 55 · principal | [4347011401](https://www.openstreetmap.org/node/4347011401) | −53,882 | −105,905 |

El atlas vincula la finca atravesada con Rambla Principal 55, Col·legi 35 y **Escolapis 10**. El nodo del 12 cita datos municipales de 2015. Se conserva la discrepancia porque la tabla de direcciones de la finca no identifica cada acceso a la galería. Las fuentes locales dejan pendientes la numeración actual, el horario, las condiciones de paso y las dimensiones libres.

## Huella, paredes y rejilla

Medidas sobre el eje local desde Escolapis hacia la Rambla. La longitud ocupada cuenta los intervalos en que el centro del jugador coincide con una celda cerrada.

| Tramo de 699239568 | Longitud (m) | Dentro de la huella (m) | Rejilla ocupada (m) |
| --- | ---: | ---: | ---: |
| 01 · Escolapis | 2,178 | 0,000 | 0,471 |
| 02 · Galería | 51,398 | 51,336 | 51,398 |
| 03 · Rambla | 9,912 | 0,023 | 1,866 |
| **Total** | **63,488** | **51,359** | **53,735** |

El eje atraviesa los cuerpos 6, 3 y 1 de esa finca. En la malla distribuida en `explora/datos/barrio.js`, las paredes verticales cortan el eje a 2,241, 17,424, 38,134 y 53,600 m del origen. Hay una pared en cada extremo y caras de los cuerpos colindantes en los dos encuentros interiores. Habilitar celdas por sí solo dejaría esas paredes en el camino.

La rejilla tiene dos cortes. El primero mide 52,397 m y se extiende desde el metro 1,707 hasta el 54,104. Incluye la huella y un margen en ambas entradas. El segundo mide 1,338 m entre los metros 57,851 y 59,190, fuera del edificio. Coincide con las cinco por cinco celdas que el generador reserva al árbol situado en (−58,59, −107,89) en `explora/datos/arbolado.json`. Ambos cortes ya están presentes en el paquete base y se mantienen al construir `Streets`.

## Recorrido exterior

Se repitió el [rodeo entre cruces](Barreras-B01.md) desde N6566237597 hasta N6566237593 por Escolapis, Col·legi y Rambla Principal. Son 112,078 m con dos tramos de acceso estimado en Escolapis y un desvío local en Col·legi. Al añadir 1,650 m por el lado de Escolapis y la aproximación de 12,372 m por la Rambla, el recorrido enlaza dos puntos situados respectivamente a 0,528 y 0,625 m de los nodos de entrada.

Los dos ramales añadidos están dentro de las áreas peatonales cartografiadas. El recorrido completo se mantiene en B01, a un mínimo de 0,583 m de la huella de la galería, y evita las 953 huellas edificadas del barrio. El controlador completó 2.526 pasos de hasta 5 cm en cada sentido sin recortes por colisión ni saltos de posición. El mayor cambio de cota por paso fue de 1,41 mm en el modelo. Estas distancias son geométricas y no acreditan anchuras reales ni permiso de tránsito.

## Reproducción

Ejecutar `python -X utf8 trabajo/diana_b01.py` desde la raíz con los datos locales de [marcha](Marcha-B01.md) y [barreras](Barreras-B01.md), Node.js y las bibliotecas geográficas del proyecto. El [script](../trabajo/diana_b01.py) corta el eje en los límites de las celdas de 25 cm y comprueba el centro de cada intervalo. Ejecuta `walk` en ambos sentidos con la rejilla original. Guarda los cortes, triángulos, posiciones y resultados en `explora/pruebas/diana-b01.json`.

## Prueba en Chrome

Ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --continuidad --diana` tras generar los datos de ambos ensayos. La prueba diferencia el [rodeo de 112,078 m entre cruces](Barreras-B01.md#continuidad-en-el-juego-compilado) del recorrido ampliado hasta las inmediaciones de las bocas.

El controlador del paquete reprodujo la marcha ampliada con los mismos pasos, distancia y salto máximo que en Node. La segunda comprobación, con la tecla W, giro automático y tiempo de simulación controlado, completó 126,100 m en 706 fotogramas por sentido. En las capturas locales `explora/pruebas/chrome-b01/diana-bocas-ida.jpg` y `diana-bocas-vuelta.jpg` se lee «Bulevar Diana». La pared y el escaparate ocupan casi todo el encuadre. El rótulo de la interfaz identifica la vía más próxima y no acredita que el jugador haya entrado en la galería.
