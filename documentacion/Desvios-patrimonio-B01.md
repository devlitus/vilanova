# Centrevila · Desvíos hacia las 49 fincas del patrimonio

**31 de diciembre de 2026.** El ensayo reduce de **318,66 a 64,26 m** la marcha acumulada con el paso terminado fuera de la capa viaria de Explora, un **79,83 %**. Conserva los 49 destinos del [ensayo revisado](Accesos-B01.md#último-giro-de-can-font) y regresa desde cada uno a P01 sin recolocar al jugador. La suma incluye tramos repetidos. El recorrido total aumenta 58,90 m.

| Control en Node y Chrome | Referencia | Alternativa |
|---|---:|---:|
| Trayectos | 98 | 98 |
| Pasos de hasta 5 cm | 523.700 | 524.900 |
| Metros caminados | 26.136,29 | 26.195,19 |
| Metros de pasos terminados fuera de la capa | 318,66 | 64,26 |
| Metros geométricos fuera de la capa | 318,77 | 64,34 |
| Colisiones | 0 | 0 |
| Salto máximo de cota por paso | 3,97 mm | 3,97 mm |

## Dónde se pierde la cobertura

La primera medida atribuye todo el paso a la celda donde termina. Para localizar los huecos sin depender del sentido de marcha se cortó cada segmento en los bordes de las celdas de 25 cm y se midieron los intervalos sin cobertura. La tabla desglosa esta segunda medida por sentido. A-68 comparte la salida de otras siete fincas.

| Intervalo | Fincas | Antes, m | Después, m |
|---|---:|---:|---:|
| Salida norte de la Vila | 41 | 0,412 | 0,395 |
| Salida hacia el sur, A-36 a A-41, A-68 y A-80 | 8 | 11,609 | 0,395 |
| Llegada a Llarga, A-18 | 1 | 7,471 | 6,844 |
| Aproximación occidental de Sant Antoni, A-21 | 1 | 14,009 | 0 |
| Llegada a Vila 7, A-68 | 1 | 28,125 | 5,958 |

**Los únicos intervalos restantes tocan un extremo.** P01 (−3, 9) está fuera de la capa. El primer giro hacia (−3,25, 9,75) llega a ella a 39,53 cm del origen. En la salida norte, el cómputo por pasos baja de 40 a 35 cm a la ida y sube de 41,59 a 44,06 cm al volver por el redondeo del último paso. La suma de ida y vuelta mejora en las 49 fincas. También quedan fuera de la capa los destinos de A-18 y A-68. Mantener estas posiciones impide obtener cobertura geométrica total con la máscara actual.

El desvío sur bordea la plaza por el oeste y recupera el eje en (−33,003208, −19,990418). A-68 usa ese mismo lado para aproximarse al Ayuntamiento. A-21 gira en (2, 321), sin atravesar el Pont del Nin. A-18 conserva el margen mínimo de 26,57 cm respecto al límite del barrio. La ausencia de cobertura en la capa viaria requiere comprobar el pavimento y los porches. Por sí sola no acredita una falta de suelo.

## Perímetro y accesos pendientes

Al exigir que el movimiento intermedio en X de `walk` permanezca también en B01, la aproximación anterior de A-47 recortaba seis pasos de ida y A-73 siete de vuelta. El controlador habitual de Explora admite esas dos líneas. En la alternativa, A-47 llega con un último segmento horizontal de 50 cm y A-73 cambia el giro anterior al destino. Sus márgenes cartográficos mínimos son solo 0,47 mm y 6,35 cm, respectivamente.

La comprobación geométrica cubre las 98 líneas completas dentro de B01. Se conservan los mismos contactos puntuales con ejes restringidos en 20 fincas, repartidos en seis puntos. Ninguna línea comparte longitud con esos ejes. El ensayo no certifica permisos de paso, anchos ni portales reales. Se mantienen los 44 frentes candidatos y las cinco llegadas al entorno. No se modifica la guía del juego, el paquete distribuido ni las escenas.

## Reproducción local

Con los datos locales del [ensayo revisado](Accesos-B01.md#revisión-del-foment) ya preparados, ejecutar desde la raíz.

```powershell
node app/proyecto/pruebas/desvios-patrimonio-b01.mjs
python trabajo/desvios_patrimonio_b01.py
```

La [prueba de marcha](../app/proyecto/pruebas/desvios-patrimonio-b01.mjs) guarda en `explora/pruebas/desvios-patrimonio-b01.json` los vértices, intervalos y métricas. Chrome 159.0.8154.113 reprodujo los 196 trayectos con el controlador compilado, instrumentado en memoria. Coincidieron con Node los pasos, distancias, metros fuera de la capa y saltos máximos. La prueba simula el controlador sin pulsar las teclas. SHA-256 de `explora/juego.js` antes de instrumentar, `897e75de9c219fbcb5af60c47afa77e936d30633b166323656bcebfa83080a23`.

El [control geométrico](../trabajo/desvios_patrimonio_b01.py) contrasta los destinos originales, los segmentos completos con el perímetro del atlas y los contactos con ejes restringidos del [inventario de B01](Red-B01.md).
