# Centrevila · Marcha de la web central y comparación por tramo

**29 de diciembre de 2026.** El controlador de la web central completó 346 de los 350 tramos interiores en ambos sentidos sin colisiones. Coinciden con los del [paseo de escritorio](Marcha-escritorio-B01.md). Al cruzar también los resultados de [Explora](Marcha-B01.md) quedan **344 identificadores comunes** con recorrido limpio de ida y vuelta entre los extremos originales. Son 204 peatonales, 118 de acceso estimado y 22 restringidos. La simulación no acredita el permiso de paso.

## Alcance del recorte de 500 × 500 m

De los 702 tramos de B01, 336 quedan fuera del mapa central y 16 entran solo en parte. El cuadro compara exclusivamente los 350 interiores. Se acepta un desvío cuando conserva los dos extremos y funciona en ambos sentidos. Una aproximación a un extremo ocupado queda fuera del recuento.

| Controlador | Directos | Desvíos | Total con ambos extremos | Pendientes |
| --- | ---: | ---: | ---: | ---: |
| Escritorio | 334 | 12 | 346 | 4 |
| Web central | 334 | 12 | 346 | 4 |
| Explora sobre esos mismos ejes | 330 | 15 | 345 | 5 |

La web central hizo 700 intentos por el eje. Hubo 668 llegadas directas, 16 con deslizamiento, 11 bloqueos y cinco orígenes ocupados. De 295.150 pasos, 1.012 se acortaron por colisión. Los 12 desvíos del escritorio admitieron la ida y la vuelta con el controlador web. El conjunto aceptado de 692 recorridos sumó 13.919,397 m sin colisiones. Se inicializó cada sentido en su extremo. El ensayo no mide continuidad entre tramos sucesivos.

## Seis tramos sin resultado completo en las tres versiones

- **T2010 · Cotxes y Santa Eulàlia.** Los dos controladores centrales completan 704378458-01 y 704378459-01. En Explora el nodo común está ocupado. El [giro de 34,035 m](Encuentros-B01.md#cotxes-y-santa-eulàlia) une los extremos libres sin alcanzar el nodo original.
- **T2011 · Les Neus.** Explora completa 609995121-01. La celda de llegada está ocupada en las dos versiones centrales. La [parada exterior en escritorio](Neus-B01.md) queda a 46 cm de la entrada.
- **T2009 · Diana.** Ninguno de los tres controladores completó 699239568-01, -02 y -03 entre sus extremos originales. El [rodeo exterior de Explora](Diana-B01.md) se evalúa aparte.

## Diferencia en el carrer del Col·legi

La única diferencia de estado entre las 700 pruebas de eje de escritorio y web central aparece al volver por B01-T2110-704404980-02. El escritorio se detuvo tras 12,344859 m y 31 pasos acortados. La web central alcanzó el final tras 53,340084 m con 20 pasos acortados. En la ida ambos sufrieron deslizamiento. El desvío de 68,179548 m por sentido pasó sin colisiones en ambos controladores.

El [script](../trabajo/marcha_web_central_b01.mjs) comprobó que la rejilla descomprimida de `app/Vilanova.html`, `paso.bin` y `walk.bin` coinciden antes de cargar los obstáculos de la web. El constructor `Streets` cambia 1.138 celdas en memoria. Al repetir la vuelta de Col·legi en la rejilla base y en la modificada, ambas dieron deslizamiento con un solo avance por paso y bloqueo al dividir cada paso en cuatro como hace el escritorio. La subdivisión basta para reproducir esta diferencia. No se modificó el juego.

## Reproducción local

Desde la raíz, con los registros de [escritorio](Marcha-escritorio-B01.md) y [Explora](Marcha-B01.md) ya generados, ejecutar `node trabajo/marcha_web_central_b01.mjs`. Se usa `walk` de `app/proyecto/src/ciudad.js` en Node.js con pasos de hasta 4,5 cm y tolerancia de llegada de 10⁻⁸ m. No se abrió una ventana de juego. Quedan pendientes el contraste visual, la entrada física y la cobertura completa del barrio.

Se generan en `explora/pruebas/` dos tablas locales. `marcha-web-central-b01.csv` registra los 724 intentos por eje y desvío. `comparativa-marcha-b01.csv` cruza los 702 identificadores, el acceso, el recorte, los estados de cada sentido por eje y el resultado final por versión. En las versiones centrales se dejan vacíos los sentidos de los tramos parciales y exteriores.
