# Estado del juego de exploración de Vilanova i la Geltrú

**Auditoría del 27 de diciembre de 2026 · Copia de trabajo en D:\Blender\vilanova.**

## Qué tenemos hoy

El resultado más concreto para un jugador es el paseo web del centro. Se empieza frente al Ayuntamiento, se elige una plaza en el mapa y se puede llegar andando por una ruta señalizada, leer la ficha del lugar y continuar a pie. El escenario mide 500 × 500 m. Sus 0,25 km² equivalen aproximadamente al **0,74 %** de los 33,99 km² del municipio. La cifra compara superficies y no mide longitud de calles transitables, fidelidad ni porcentaje de desarrollo terminado. [Guía del juego](Juego-web.md) · [Objetivo municipal](README.md)

En escritorio hay un paseo central y tres variantes Centre i Mar con lanzador propio. Para extender la ciudad hay un atlas, terreno, edificios, fachadas y estudios de plazas en diferentes etapas de revisión. La carpeta de trabajo contiene 88 archivos Blender, incluidas versiones anteriores, pruebas y respaldos. Contarlos como lugares visitables inflaría la cobertura. [Inventario por barrios](Modelos-3D.md)

**El primer problema que conviene resolver está en el paseo de escritorio.** Las variantes Centre i Mar permiten aparecer en destinos del litoral, pero el mapa de colisiones cierra el borde sur del centro. Para el objetivo de explorar el municipio de forma continua, abrir y comprobar ese paso aporta más que añadir otro destino de viaje inmediato.

## Paseo de escritorio y continuidad del terreno

Blender 5.3.1 abrió en segundo plano las cuatro escenas. Los cuatro lanzadores llaman a un controlador de paseo. El paseo central ofrece seis plazas, marcha y carrera, personaje animado, dos cámaras y mapa. La guía describe terreno plano y fachadas genéricas en esta edición. El relieve web cuenta con su propia exportación. [Guía de escritorio](Paseo-Blender.txt) · [Lanzador central](../Pasear.cmd)

| Escena del lanzador | Objetos cargados | Bibliotecas enlazadas | Puntos de visita en el controlador |
| --- | ---: | ---: | ---: |
| Paseo | 1.268 | 0 | 6 |
| Centre i Mar | 2.585 | 1 | 10 |
| Centre i Mar 02 | 2.661 | 9 | 18 |
| Centre i Mar 03 | 2.756 | 10 | 20 |

Las bibliotecas enlazadas se resolvieron mediante rutas relativas. Se simularon diez pasos por tecla de movimiento en cada destino. Todos los puntos iniciales estaban libres. En la variante 03 hay accesos a playa, frente marítimo, puerto, nueve edificios y las paradas de bus y taxi. La referencia de estas últimas es de 2025. El plan de edificios describe una fase anterior: para saber qué carga cada paseo importa la escena concreta. [Controlador de Mar 03](../enlaces/paseo03.py) · [Referencias de la estación](Referencias-estacion.md)

**Dónde se corta el paseo.** Al pasar hacia el sur, el controlador cambia de la rejilla central a la marítima en Y = −250 m. En las tres variantes, las nueve filas de la rejilla central entre Y = −250 y −248 m están completamente bloqueadas. La prueba local de cada destino explica por qué se puede caminar después de un salto pese a esa discontinuidad. La apertura y el movimiento se comprobaron en segundo plano. El manejo manual de la ventana de Blender, la legibilidad del mapa y el rendimiento visual quedan pendientes. [Cambio de rejilla](../enlaces/paseo03.py) · [Mapa marítimo](../enlaces/mapa02.npz)

## Lo que encuentra el jugador en la web

| Parte del paseo | Implementación y alcance |
| --- | --- |
| Movimiento | Caminar y correr, orientar la cámara, alternar primera y tercera persona y utilizar controles táctiles. El personaje sigue el relieve y un mapa de paso de 25 cm limita el movimiento. |
| Orientación | Calle o plaza actual, mapa, distancia, desnivel aproximado, indicaciones en el suelo y recálculo al desviarse. El viaje inmediato permite inspeccionar un destino sin recorrer sus accesos. |
| Destinos | Plaça de la Vila, dels Cotxes, de Miró de Montgròs, de les Neus, de les Cols y de Soler i Gustems. Cada una tiene una ficha. El contador de visitas dura la sesión. Les Cols está junto al límite norte del escenario. |
| Ambientación | Iluminación de día y atardecer, arbolado, mobiliario y pavimentos. La Plaça de la Vila concentra el detalle. El paseo discurre por exteriores y carece de simulación de tráfico. |
| Distribución | El HTML autónomo ocupa 10.434.145 bytes. Incluye la ciudad, el paseante, el relieve y las colisiones. Admite apertura directa o servidor local. Requiere WebGL 2. |

La fuente editable de la web está en [app/proyecto](../app/proyecto/). El [compilador](../app/proyecto/herramientas/compilar.mjs) empaqueta los datos exportados y el código Three.js. Editar un edificio en Blender exige volver a exportar lo afectado, actualizar el mapa de paso si cambia la geometría transitable y recompilar el HTML. [Controles y alcance](Juego-web.md) · [Destinos y movimiento](../app/proyecto/src/ciudad.js)

## Pruebas sobre la entrega web

- **Navegación.** Desde app/proyecto, la prueba de rutas recorrió los 30 pares dirigidos entre las seis plazas. También pasaron el desplazamiento lateral, la distancia diagonal y el choque frontal contra un muro. [Prueba de rutas](../app/proyecto/pruebas/rutas.mjs)
- **HTML entregado.** Al ejecutar en memoria el compilador se obtuvieron exactamente los mismos 10.434.145 bytes que en la entrega. Chrome abrió el HTML directamente. Pasaron el inicio y avance de una ruta (de 75 a 73 m restantes), los cambios de cámara y luz, el mapa, el viaje a las seis plazas, las fichas y la ayuda. El servidor del lanzador respondió HTTP 200 en el puerto 4178, entregó los mismos bytes y Chrome mostró la interfaz en la Plaça de la Vila. [Compilador](../app/proyecto/herramientas/compilar.mjs) · [Prueba de navegador](../app/proyecto/pruebas/navegador.mjs)
- **Accesibilidad del mapa.** Tras aplicar los obstáculos, las 1.228.430 celdas transitables de 25 × 25 cm quedaron conectadas a la Plaça de la Vila en el grafo de navegación. Representan unos 76.777 m² de suelo virtual transitable dentro de los 250.000 m² del escenario. Esta medida permite comparar futuras ampliaciones con el centro actual. Antes de extender la rejilla a todo el municipio conviene probar la carga por sectores y la continuidad de las rutas en sus bordes.
- **Pantalla táctil.** En una vista emulada de 390 × 844 se comprobó el mapa, el salto a destino, la ficha y el cambio de cámara mediante toques. El ensayo no mide el desplazamiento con la palanca táctil.
- **Cómo repetir.** Entrar en app/proyecto y ejecutar `npm test` y `npm run test:web`. La segunda prueba utiliza Chrome y guarda capturas. El ensayo de rutas cubre el trayecto completo sobre los datos de movimiento. El ensayo de navegador comprueba interacción y un tramo corto de marcha. Quedan por medir fluidez en equipos concretos y uso táctil en un teléfono físico.

## Qué grado de fidelidad tiene el centro

La revisión geográfica del 16 de diciembre contrastó la huella edificada con Catastro y obtuvo un solapamiento agregado de 0,9308 sobre el recorte central. De 1.101 volúmenes analizados, 906 usan una altura estimada a partir de las cubiertas y 195 conservan la altura de la maqueta. De los 656 volúmenes con huecos generados, 474 siguen un número de plantas catastral y 182 una división aproximada. La posición de puertas y ventanas y muchos acabados siguen siendo interpretaciones. Estos resultados proceden del control guardado. [Método, fechas y límites](Fidelidad-web.md) · [Mediciones por objeto](../app/proyecto/geodatos/contraste.csv)

Para contrastar cambios hay ortofoto provisional de 2026 sin día de vuelo conocido, Catastro de agosto de 2026, relieve LiDAR del ciclo 2021–2023 y callejero OSM consultado el 16 de diciembre de 2026. El terreno web se muestrea cada 2 m. Un recorrido puede superar la prueba de colisiones y seguir necesitando revisión visual de un escalón, un portal o una rampa. [Fuentes del centro](Fidelidad-web.md)

## Material disponible para ampliar el juego

| Conjunto | Qué hay en esta copia | Qué falta para usarlo en un recorrido |
| --- | --- | --- |
| Municipio | 33 bibliotecas de zona, para 18 barrios y 15 sectores de trabajo. El CSV de alturas contiene 454 lotes distintos. El registro de fincas sin volumen contiene 64 filas. | Falta la escena maestra Vilanova - Global.blend en la raíz. Hay un constructor. Antes de usar este conjunto como base jugable conviene montar una copia de revisión, comprobar escala y enlaces y recorrer la unión entre dos zonas. [Inventario](Modelos-3D.md) · [Constructor](../global/taller/maestra.py) · [Fincas pendientes](../global/datos/sin_volumen.csv) |
| Fachadas y locales de Centrevila | Biblioteca de cinco tipos de fachada, biblioteca de ocho objetos para locales y modelo independiente del Círcol Catòlic. | Sus guías apuntan a explora/Explorar.html, ausente de esta raíz. El juego disponible es app/Vilanova.html. Hace falta identificar la exportación que corresponde a cada aplicación antes de dar los comercios por incorporados. [Fachadas](../fachadas/LEEME.md) · [Locales](../locales/LEEME.md) |
| Plazas | Plan para 34 piezas. La revisión 03 documenta 14 plazas distintas con estudios de terreno. En plazas03 está el conjunto local de nueve. El plan registra 6 de 23 tareas completadas. | Revisar primero la nave que se superpone a C02, el umbral y la rampa de P10 y el talud de M15, con 13 diferencias superiores a 15 cm frente a la ciudad. El plan requiere aprobación expresa del lote completo antes de enlazarlo. [Plan](PLAN-PLAZAS.md) · [Mediciones](Revision-plazas.md) · [Galería](../plazas03/Galeria.html) |
| Frente marítimo | Nueve exteriores con segunda revisión. El plan registra la torre del faro ya enlazada y ocho estudios posteriores fuera de la escena global. Existen además estudios de estación y viario. | Revisar la identificación de la torre próxima al Molí, las caras al muelle de Dradisa y la Llotja y las aberturas de la estación. Distinguir la versión enlazada de cada edificio de su revisión independiente. [Plan marítimo](PLAN-MAR.md) · [Revisión por edificio](Revision-edificios.md) |
| Incidencias de fidelidad | El registro local reúne dos muros para revisar, 18 cuerpos de edificio para revisar, ocho sin evidencia suficiente y 55 propuestas de local pendientes (43 sin coincidencia fiable y 12 sin espacio). | Seleccionar primero los casos que afecten al próximo paseo. Cada fila representa una duda o una propuesta y requiere evidencia antes de corregir geometría. [Registro](Pendientes.csv) |


## Por dónde seguir

| Orden propuesto | Trabajo | Criterio para darlo por terminado |
| --- | --- | --- |
| 1. Abrir la conexión centro–litoral en Mar 03 | Localizar una calle real que cruce el borde sur, comprobar su rasante y corregir el mapa de paso en ese cruce. Conservar los obstáculos del resto del borde. | Una prueba recorre el cruce en ambos sentidos. Desde el lanzador de Mar 03, una persona sale del centro y entra a pie en el sector marítimo sin usar un salto. |
| 2. Elegir un solo tramo de ampliación | Como candidato, estudiar la conexión Plaça de la Vila–estación de Vilanova. La salida ya existe en la web y el destino cuenta con estudios de edificio y viario. Levantar primero el trazado real, la longitud que queda fuera del recorte, las referencias fechadas y los modelos reutilizables. | Hay un trazado continuo identificado, con los cruces, cotas y fachadas ordinarias que necesitan trabajo. Se conoce qué parte hay que exportar y qué detalles son estimados. |
| 3. Hacer jugable ese tramo y medirlo | En una versión de trabajo, integrar terreno, edificios y obstáculos del tramo. Ensayar la ida y la vuelta a pie, en ambas cámaras, prestando atención a los bordes del antiguo recorte, aceras, rampas y accesos. | Se llega andando en ambos sentidos, sin salto de cota ni paso a través de edificios. Las seis plazas conservan sus rutas. Se registra rendimiento en un equipo identificado, se prueba el control táctil en un teléfono y se actualiza la cobertura en la guía web. |
| 4. Ampliar por recorridos comprobados | Repetir el procedimiento con el siguiente barrio. En paralelo, seguir el orden de revisión de las plazas C02, P10 y M15 y someter el lote completo a revisión antes de enlazarlo. | Cada ampliación tiene entrada reproducible, conexión a la zona anterior, referencias fechadas y una extensión jugable registrada. |

La conexión con la estación es una propuesta para decidir el siguiente hito. Aprovecha trabajo existente y permite medir el progreso con una pregunta concreta: ¿se puede salir de la plaza, seguir las calles y llegar a la estación a pie?



