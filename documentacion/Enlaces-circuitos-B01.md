# Centrevila · Enlaces con el circuito principal de Explora

**31 de diciembre de 2026.** Desde C01 se ensayó la ida y vuelta a cada uno de los 14 circuitos secundarios. En Chrome se completaron los 28 trayectos dentro de Centrevila, con **23.330 pasos de hasta 5 cm, 1.163,60 m y cero colisiones**. El mayor cambio de cota fue de 7,81 mm por paso. Once enlaces evitan los 34 ejes con restricción explícita del inventario y los tres trazados de la Bomba quedan como diagnóstico. Los 11 enlaces suman 1.007,22 m, incluidos 109,19 m de pasos que terminan fuera de la capa viaria.

El [ensayo de circuitos](Marcha-B01.md#circuitos-continuos-en-chrome) había recorrido por separado los 625 tramos de C01 y los 38 tramos de C02 a C15. La prueba nueva conduce desde un extremo de C01 hasta un punto del circuito secundario y regresa desde allí con la misma posición del jugador. La comprobación de cada circuito completo corresponde al ensayo anterior.

| Circuito | Tramos | Longitud por sentido (m) | Fuera de la capa, ida y vuelta (m) | Resultado |
|---|---:|---:|---:|---|
| C02 | 11 | 9,80 | 0 | Sin contacto con ejes restringidos |
| C03 | 6 | 71,69 | 0 | Enlace entre Sant Josep y l’Ametller |
| C04 | 5 | 1,91 | 0 | Sin contacto con ejes restringidos |
| C05 | 3 | 1,38 | 0 | Sin contacto con ejes restringidos |
| C06 | 2 | 55,73 | 0 | Lateral derecho del bolardo de Lleida |
| C07 | 2 | 3,01 | 6,02 | Sin contacto con ejes restringidos |
| C08 | 2 | 33,19 | 4,49 | Conexión en un vértice interior |
| C09 | 1 | 6,42 | 0 | Sin contacto con ejes restringidos |
| C10 | 1 | 24,76 | 0 | Diagnóstico, cruce con el tramo 05 de la Bomba |
| C11 | 1 | 27,43 | 0 | Diagnóstico, cruce con el tramo 05 de la Bomba |
| C12 | 1 | 25,99 | 0 | Diagnóstico, cruce con el tramo 04 de la Bomba |
| C13 | 1 | 177,66 | 49,48 | Camí del Mas de l’Artís pasando por C03 |
| C14 | 1 | 34,04 | 0 | Giro de Cotxes a Santa Eulàlia |
| C15 | 1 | 108,78 | 49,20 | Rodeo del arco de Sant Antoni |

Los trazados de C06, C14 y C15 proceden de los ensayos del [bolardo de Lleida](Bolardos-B01.md), el [giro de Cotxes](Encuentros-B01.md) y el [rodeo de Sant Antoni](Sant-Antoni-B01.md#rodeo-exterior-verificado-en-chrome). El extremo de C08 que cae dentro de B01 coincide con un eje restringido. Se llegó a un vértice intermedio del mismo circuito, a 2,99 m del eje restringido más cercano. El control geométrico confirma que la línea completa de cada enlace cae dentro del perímetro y que los once trazados sin contacto mantienen al menos 2,99 m de separación de los ejes restringidos. El margen mínimo al perímetro en C02, C03, C09 y C13 es inferior a 1 mm en el atlas. Las cifras describen la geometría del juego y quedan pendientes los anchos y permisos efectivos en calle.

## Desvíos con mayor cobertura viaria

En C03 se compararon 72 parejas de extremos. La ruta de 71,69 m gana 21,05 m por sentido y elimina el intervalo geométrico de 42,95 m fuera de la capa viaria. Conecta el carrer de Sant Josep con un extremo distinto del carrer de l’Ametller. En C13 se probaron 32 pares en la rejilla transitable y 453 pares con ambos extremos sobre la capa viaria. También se ensayó continuar hacia C13 desde la llegada pavimentada de C03. Este enlace combinado ganó 35,84 m por sentido y redujo de 145,34 a 49,48 m la suma de pasos fuera de la capa en ida y vuelta. El mayor intervalo geométrico bajó de 49,58 a 15,06 m, y queda otro de 8,32 m en la aproximación final. Los intervalos se midieron cortando los segmentos en los bordes de las celdas de 25 cm. El valor de pasos atribuye cada paso entero a la celda donde termina.

## Paso pendiente en el carrer de la Bomba

C10, C11 y C12 tienen un tramo de destino cada uno, junto a la vía 98110933 del inventario, etiquetada `access=destination`. Se amplió la búsqueda a 462 extremos interiores de C01 separados más de 2 m de los ejes restringidos, y a los extremos y cuartos de los tramos de destino que caen dentro de B01 y quedan a más de 20 cm de esos ejes. La búsqueda excluyó los centros de celda a 20 cm o menos de un eje restringido. Ninguna de las 1.386 parejas de C10, 1.386 de C11 y 1.848 de C12 produjo un enlace admisible con esta máscara. Los trazados de diagnóstico, que usan la rejilla habitual de colisión, intersectan el tramo restringido en un solo punto cada uno. Queda por contrastar el alcance de la etiqueta para peatones y la posibilidad de paso dentro de B01. [Inventario y barreras de Centrevila](Barreras-B01.md)

### Uso peatonal y control de vehículos

El [itinerario municipal por la Rambla](https://www.vilanova.cat/directori/detall?id=40756), consultado el 31 de diciembre de 2026, propone subir por la Bomba hasta la plaça de Sant Antoni. El [anuncio del 3 de noviembre de 2010](https://www.vilanova.cat/noticies/detall?id=77894468) incluye esta calle entre los puntos de control de matrículas. Las fuentes documentan un paseo a pie y una restricción de vehículos en el mismo corredor.

El cruce de C10 y C11 afecta al tramo 05 de la vía 98110933 y el de C12 al 04. Al cotejar los extremos con `detalle-tramos-b01.csv`, los tres destinos corresponden al carrer dels Corralets en T1911. Los ejes 846504901 y 846504902 figuran como peatonales y el 98216217 tiene acceso estimado. El itinerario municipal no detalla los tres giros hacia Corralets. Se conserva la clasificación original para reproducir los ensayos y se mantiene pendiente comprobar sobre el terreno la señalización y el paso libre en esos puntos.

## Reproducción local

Ejecutar desde la raíz con los datos locales de [marcha por tramo](Marcha-B01.md#método-y-evidencia-local) y [continuidad](Barreras-B01.md#marcha-continua-por-enlaces-y-rodeos) ya disponibles.

```powershell
node app/proyecto/pruebas/enlaces-circuitos-b01.mjs
python trabajo/enlaces_circuitos_b01.py
node app/proyecto/pruebas/desvios-patrimonio-b01.mjs
python trabajo/desvios_patrimonio_b01.py
```

El [ensayo de enlaces](../app/proyecto/pruebas/enlaces-circuitos-b01.mjs) guarda en `explora/pruebas/enlaces-circuitos-b01.json` los extremos, vértices, intervalos viarios y estadísticas de ida y vuelta. La sonda carga `Explorar.html` en Chrome 159.0.8154.113 y llama a `walk` en el paquete compilado instrumentado en memoria. Compara los pasos, distancias, metros fuera de la capa y cambios máximos de cota con Node. La sonda automatiza la marcha del controlador. El manejo con teclado corresponde a las pruebas del lanzador. SHA-256 de `explora/juego.js` antes de instrumentar, `897e75de9c219fbcb5af60c47afa77e936d30633b166323656bcebfa83080a23`.

La misma sonda se volvió a ejecutar con los 196 trayectos de referencia y desvío de las 49 fincas patrimoniales. Chrome reprodujo las métricas de Node. Shapely confirmó los 98 trayectos alternativos dentro del perímetro y los mismos seis puntos de contacto que el ensayo anterior, distribuidos entre 20 fincas. Los pasos fuera de la capa sumaron 318,66 m en la referencia y 64,26 m en los desvíos. [Ensayo patrimonial](Desvios-patrimonio-B01.md)
