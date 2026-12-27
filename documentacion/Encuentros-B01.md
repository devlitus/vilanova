# Centrevila · Cotxes, Santa Eulàlia y Sant Antoni

**27 de diciembre de 2026.** La simulación en Explora permite enlazar Cotxes y Santa Eulàlia sobre la superficie viaria. **En Sant Antoni sigue pendiente el paso bajo el edificio.** Estas pruebas complementan la [marcha por tramo](Marcha-B01.md). Conservan la geometría, los obstáculos y los resultados anteriores.

| Encuentro | Metros por sentido | Pasos por sentido | Fuera de la capa viaria, ida y vuelta | Mayor cambio de cota por paso |
|---|---:|---:|---:|---:|
| Cotxes y Santa Eulàlia | 34,035 | 682 | 0 m y 0 m | 1,26 mm |
| Sant Antoni por el sur | 111,010 | 2.225 | 50,50 m y 50,44 m | 2,46 mm |

## Cotxes y Santa Eulàlia

Los tramos T2010-704378458-01 y T2010-704378459-01 comparten el nodo 6614884063. Su posición queda 32,5 cm fuera de la esquina de `3347601CF9634N_part4`. La celda del nodo es vecina diagonal de la huella y cae dentro del margen de colisión.

El recorrido continuo entre los dos extremos libres, con un giro en X 17,75 e Y 86,50, pasa por superficie viaria en ambos sentidos. El nodo original sigue ocupado. Se puede conservar la esquina y probar ese giro en el navegador antes de ajustar las indicaciones del paseo.

## Sant Antoni

El [ensayo del Pont del Nin](Sant-Antoni-B01.md) confirma que la malla cierra ambas bocas. La simulación aislada de paso no modifica la versión jugable.

Los tramos T2011-151043682-02, T2011-802728494-01 y T2011-802728495-01 se unen en los nodos 7508913937 y 7508913938. El primero cae 2,2 cm dentro de `3349309CF9634N_part3` y el segundo 2,3 cm fuera. La máscara del edificio bloquea los dos. El extracto local de [OpenStreetMap](https://www.openstreetmap.org/copyright) del 19 de diciembre de 2026 identifica el [eje intermedio](https://www.openstreetmap.org/way/802728494) como `tunnel=building_passage`. El modelo trata esa huella como maciza.

El rodeo hacia Sant Pere es transitable en el controlador pero sale de la capa viaria. Al limitar la búsqueda a celdas libres de esa capa dentro de B01, se agotaron 794.496 celdas conectadas por cuatro vecinos sin alcanzar el otro extremo. La prueba deja abierto el itinerario público. Conviene contrastar la entrada y la salida, el ancho libre y la altura del paso antes de modificar la planta baja.

## Reproducción

Ejecutar `node trabajo/encuentros_b01.mjs` desde la raíz con los datos locales de [marcha](Marcha-B01.md), Python, Pillow y las bibliotecas geográficas del proyecto. El [ensayo](../trabajo/encuentros_b01.mjs) reproduce el pintado de cada huella de `atlas/datos/cuerpos.geojson` con el margen de 1,42 celdas de 25 cm de `explora/taller/barrio.py`. Verifica que la base ya bloquea los tres nodos antes de añadir mobiliario y terrazas.

Los cuatro recorridos usan `walk` y `Streets` en pasos de hasta 5 cm, sin recolocar al jugador entre vértices. Todos acabaron sin colisiones ni error final dentro del perímetro de B01. Se acumula distancia fuera de vía cuando el paso termina en una celda sin pavimento viario. La evidencia local `explora/pruebas/encuentros-b01.json` conserva puntos, distancias y resultados. El ensayo no mide el espacio real ni acredita permisos de paso.
