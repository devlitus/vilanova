# Plan de implementación por barrios

**Objetivo de cada fase:** entregar un barrio completo que se pueda abrir y recorrer a pie, con todas sus calles, las carreteras que lo atraviesen, las plazas y todos los edificios existentes, incluidos los históricos. El alcance de los edificios es su exterior completo y los pasos públicos que los atraviesan, como porches o pasajes. Los interiores privados quedan fuera del paseo.

El primer paso es verificar Centrevila (B01). El siguiente barrio previsto es Nucli Antic (B02), seguido de La Geltrú (B03) y Barri de Mar (B04). La conexión con la estación propuesta en el [diagnóstico inicial](Estado-del-juego.md) se comprueba en B04. Cada fase produce una versión acumulativa del juego con una entrada en el mapa para el barrio nuevo, la escena editable en Blender, sus recursos vinculados y la exportación web.

## Cómo usar el plan

Cada tarea y subtarea se cierra con pruebas y un commit individual. El panel local muestra las casillas de este plan. Solo se solicita el paso al siguiente barrio cuando todas están en verde, el entregable se ha verificado y el acta recoge las evidencias. El cambio requiere autorización expresa del responsable.

Las 18 fases corresponden a los barrios B01–B18 del atlas. Para cubrir también el término municipal, 15 sectores exteriores R se distribuyen como lotes complementarios entre esas fases. Esta asignación es una propuesta de producción y respeta los límites originales del atlas. Cada finca, tramo y estudio conserva su código y tiene un único responsable. Una zona compartida se ensaya desde ambos lados. En sectores rurales se incluyen caminos públicos, masías, construcciones dispersas, puentes y accesos con las mismas reglas de inventario y juego. [Atlas](../atlas/Atlas.html) · [Lotes](../atlas/datos/lotes.csv)

Centrevila está implementado y solo queda [verificar la entrega](Verificacion-Centrevila.md). En B02–B18 se contrastará el avance con las entregas existentes al retomar cada fase. Las cifras de las fichas cuentan referencias catastrales del atlas. Una referencia puede contener varios cuerpos. Al comenzar la fase se contrastan con ortofoto fechada, Catastro y observaciones de calle para incluir altas, bajas, edificios sin referencia y diferencias en los límites.

## Tareas y subtareas obligatorias en cada fase

| Tarea | Subtareas | Evidencia para cerrarla |
| --- | --- | --- |
| 1. Fijar el inventario | Recortar el barrio y sus sectores asignados. Enumerar por identificador los tramos de calle, carretera y camino, cruces, plazas, referencias edificadas y cuerpos. Consultar el catálogo patrimonial municipal por emplazamiento, incluyendo elementos sin estudio previo. Registrar fuente, fecha y dudas. | Listado por lote con totales y mapa de cobertura. Toda diferencia de fuentes tiene una resolución o sigue abierta. |
| 2. Construir el espacio público | Ajustar terreno y rasantes. Modelar aceras, calzadas, plazas, rampas, escaleras, muros y mobiliario que afecte al paso. En carreteras, reproducir sección, enlaces y pasos inferiores o elevados. Distinguir calzada, paso público y acceso restringido. | Cada tramo tiene geometría, extremos conectados y régimen peatonal contrastado. Si el barrio carece de carretera, dejar constancia tras revisar la red completa. |
| 3. Completar la edificación | Modelar todos los cuerpos existentes por finca y enlazar su geometría a la escena. Resolver alturas, cubiertas, medianeras, retranqueos, portales y fachadas visibles a pie, también en viviendas corrientes y naves. Para cada inmueble histórico, levantar un modelo identificable y contrastar silueta, huecos, materiales y relación con la calle con referencias fechadas. | Conciliación de inventario y escena por identificador. Cero edificios existentes sin representar, cero cuerpos provisionales pendientes de sustituir y cero bienes históricos identificados pendientes de modelar. Los detalles estimados se señalan en su ficha. |
| 4. Integrar el barrio jugable | Vincular la biblioteca Blender, exportar la versión web por sectores, actualizar terreno, mapa, colisiones y rutas. Añadir punto inicial, nombres de vía, destinos y transiciones con barrios entregados. En plazas sujetas al plan específico, tramitar la revisión y aprobación del lote antes de enlazar las piezas. | La versión distribuida carga recursos y permite entrar al barrio, orientarse y salir a pie por los pasos públicos reales. [Plan de plazas](PLAN-PLAZAS.md) |
| 5. Recorrer y entregar | Evaluar cada tramo peatonal en ambos sentidos cuando proceda, cada cruce de límite con zonas entregadas y cada acceso público a patrimonio. En vías sin paso peatonal comprobar la barrera y el itinerario público disponible. Contrastar fachadas a altura de peatón. Probar desde los lanzadores de escritorio y web, registrar equipo, fluidez, capturas e incidencias y repetir las rutas anteriores. | Acta por fase con versión, archivos, tramos probados/previstos, edificios representados/inventariados, patrimonio comprobado/inventariado y defectos pendientes. Se exige cobertura completa, sin rutas públicas cortadas, huecos de suelo ni edificios ausentes. Actualizar la guía web y el seguimiento por lote. |

La cobertura se comprueba por identificadores además de por totales, para detectar una omisión aunque otro objeto esté duplicado. Un solar, un derribo acreditado o una carretera sin acera se documentan según lo que existe. Un tramo pendiente de comprobación mantiene abierta la fase. [Red viaria](../global/datos/red.geojson) · [Edificios](../atlas/datos/edificios.csv) · [Seguimiento](../atlas/Seguimiento.csv)

## Fases y entregables

### Fase 01 · Centrevila (B01)

**Base de trabajo:** 13 lotes y 953 referencias edificadas en el barrio. [Ficha y mapa de Centrevila](../atlas/fichas/B01.html) · [Fotos y visor de Centrevila](Fotos-Centrevila.html)

**Marcha comprobada en ambos sentidos.** Explora completa 697 de 702 tramos, incluidos los tres ejes del Pont del Nin. En el [paseo de prueba de B01 en Blender](Paseo-B01.md), 647 se completan entre extremos originales y 47 requieren recortar el extremo junto al límite. Los ocho restantes siguen pendientes en ese paseo. En el recorte central, Pasear.cmd y la web central completan 346 de 350. [344 coinciden con Explora](Marcha-web-central-B01.md), incluidos 22 con acceso restringido. Estas cifras miden la marcha virtual.

- [x] **Implementación completada** según confirmación del responsable del proyecto.
- [x] **Inventario de fachadas contrastado con el atlas.** Los [2.074 frentes](../fachadas/Frentes.csv) corresponden a 948 referencias distintas. Las [cinco restantes](../fachadas/SinModulo.csv) tienen [dictamen individual](../fachadas/Revision.csv). Los dos grupos cubren las 953 referencias de B01.
  - [x] Conciliar las 953 referencias de los 13 lotes con las tablas de fachadas.
  - [x] Identificar las cinco excepciones sin frente modular.
- [x] **Recuperar y probar la versión web de trabajo.** Comprobados los 13 puntos de llegada, las 302 rutas de locales, los 42 trayectos del circuito y la reapertura del paquete de prueba. [Resultados y límites](Verificacion-Centrevila.md)
  - [x] Contrastar los 2.074 frentes del juego con el inventario.
  - [x] Abrir las vistas de llegada de los 13 lotes en Chrome.
  - [x] Calcular la accesibilidad de 302 locales y repetir la ruta móvil a la Biblioteca.
  - [x] Simular 21 pares de ida y vuelta con el controlador de movimiento.
  - [x] Extraer el paquete de prueba, abrir el juego e iniciar una ruta.
- [ ] **Verificar la entrega** y registrar el resultado en el [acta de Centrevila](Verificacion-Centrevila.md). Identificar las versiones de escritorio y web que contienen B01 y comprobar en ellas las fachadas, los [locales](../locales/anclajes027.csv) y las [incidencias anteriores](Pendientes.csv). La [auditoría del centro](Estado-del-juego.md) acredita pruebas sobre seis plazas y un recorte web de 500 × 500 m.
  - [x] Conciliar las incidencias de la revisión con las tablas de origen. [Contraste de los 66 casos](Contraste-B01.md). La comprobación documental no cierra las incidencias de campo.
  - [ ] Verificar los 26 cuerpos y los pasos bajo porches sin cerrar accesos por estimación. [26 huellas cotejadas](Contraste-B01.md). Quedan por acreditar los huecos en planta baja.
    - [x] Contrastar la subparcela exacta de cada uno de los 26 cuerpos con la cartografía de Catastro. [Resultados](Comprobaciones-campo-B01.md).
  - [x] Contrastar las 39 ubicaciones comerciales con referencias fechadas. [Control documental de las 39](Contraste-B01.md). Solo coinciden 11 nombres y portales. La verificación de escaparates sigue abierta dentro de la entrega.
  - [ ] Comprobar la separación del muro de Mas de l’Artís junto a Hospital. [Separación cartográfica de 0,492 m al eje](Contraste-B01.md). [Ortofotos, topografía y separación a la finca](Referencias-Hospital-B01.md). [Abrir visor local](../explora/pruebas/Hospital-B01.html). Pendiente la anchura libre real.
  - [ ] Medir los umbrales de la Vila y contrastar cotas y accesos de las plazas. [Seis arcos y 695 secciones](Umbrales-B01.md). Hay paso lateral hasta Cotxes en ambas versiones web. [Fotos de los porches y obras de Cotxes](Referencias-Vila-B01.md). Faltan medidas de campo.
  - [ ] Contrastar el inventario patrimonial y los exteriores con las referencias por finca. [Contraste inicial de 59 fichas históricas](Patrimonio-B01.md). [228 cuerpos de 49 fincas tras separar Cabanyes y el Foment](Patrimonio-B01.md#cols-1-y-santa-madrona-1). [Visor de las veinte cotas de Cotxes 6 y 7](../explora/pruebas/Cotxes67-B01.html). [47 vistas a pie de calle](Accesos-B01.md#vistas-a-pie-de-calle). [A-68 identificada desde la plaza](Patrimonio-B01.md#a-68--identificación-de-la-casa-de-la-vila). [Cuatro exteriores en Chrome](Patrimonio-B01.md#cuatro-exteriores-en-chrome). [Seis vistas oblicuas de Freixedes y Bolet](Oblicuas-B01.md). [Bolet presenta un balcón abierto. El perfil LiDAR localiza el mirador de Freixedes entre dos cuerpos y confirma que falta el remate](Singulares-B01.md). [41 posiciones de entrada y 8 de parcela](Portales-B01.md). [Cinco aproximaciones revisadas en Chrome](Aproximaciones-portales-B01.md). Quedan pendientes los accesos reales.
    - [x] Resolver la pertenencia a Centrevila de las 13 fichas históricas sin coincidencia inicial. [Resultados](Catalogo-revisado-B01.md).
    - [x] Revisar las 15 vistas de las cinco paradas patrimoniales del paseo de escritorio. [Resultados](Vistas-catalogo-B01.md).
    - [x] Sustituir la vivienda genérica de Sant Sebastià 7B por la portada de la capilla y comprobar tres vistas web. [Resultados](Capilla-web-B01.md).
  - [x] Verificar qué recursos del barrio carga cada lanzador de escritorio y web. [Escritorio](Escritorio-B01.md) y [web](Verificacion-Centrevila.md). El escritorio central alcanza ocho de los trece lotes.
- [ ] **Validar el recorrido de los 13 lotes** desde los lanzadores de la entrega. Anotar por tramo y por versión el resultado de la marcha en ambos sentidos, los accesos, las colisiones y los cambios de cota. Cerrar B01 cuando el acta acredite la cobertura completa y los criterios de las cinco tareas comunes. Registrar los cruces hacia barrios futuros para probarlos al incorporar el otro lado. [Marcha desde la Vila](Itinerarios-B01.md). Diez enlaces ordinarios, uno ampliado y dos por el lateral de Sant Josep. [Guía corregida en los 13 destinos desde la Vila](Guia-interior-B01.md).
  - [x] Cruzar los 355 elementos viarios del juego con los límites de los 13 lotes. [Inventario y límites de la prueba](Verificacion-Centrevila.md)
  - [x] Identificar tramos y cruces por lote, diferenciando acceso peatonal y restringido. [702 tramos y 209 cruces](Red-B01.md). [Contraste de los dos perímetros](Red-B01.md#diferencias-de-perímetro). Las restricciones se clasifican según las fuentes disponibles.
  - [x] Comprobar la marcha continua desde la Vila hasta cada uno de los 13 puntos de lote y el regreso dentro de B01 con el controlador web. [26 recorridos de prueba en Chrome](Norte-B01.md#verificación-de-las-trece-llegadas-en-chrome).
  - [ ] Verificar ida y vuelta por tramo, accesos al patrimonio, rasantes y colisiones. [Simulación en los 702 tramos](Marcha-B01.md). [14 circuitos sobre 666 tramos sin restricción explícita](Pont-web-B01.md). [Prueba en Chrome](Encuentros-B01.md). [Desvíos de Recreo y Sant Gervasi en ambos sentidos](Marcha-B01.md#recreo-y-sant-gervasi-en-chrome). El giro de Cotxes conecta con Santa Eulàlia. [Desvío interior de Santa Eulàlia](Marcha-B01.md#santa-eulàlia-y-el-límite-de-centrevila). En Sant Antoni ya se puede cruzar el arco en Explora. [Fotos y perfiles de ambas bocas](Referencias-Pont-B01.md). [Rodeo exterior de 108,78 m](Sant-Antoni-B01.md#rodeo-exterior-verificado-en-chrome). [Diana admite un rodeo exterior de 126,10 m entre accesos](Diana-B01.md), [también verificado en escritorio](Diana-escritorio-B01.md). [98 trayectos interiores a 49 fincas con el Foment y el giro de Llarga corregidos](Accesos-B01.md#último-giro-de-can-font). Quedan pendientes los portales reales y la cobertura completa.
    - [x] Ensayar las 98 alternativas a las 49 fincas conservando ambos extremos y comprobar los huecos de la capa viaria. [Resultados](Desvios-patrimonio-B01.md).
    - [x] Comprobar la ida y vuelta a las cinco fincas adicionales del catálogo desde la Vila. [Resultados](Accesos-catalogo-B01.md).
    - [x] Instalar los cinco paseos patrimoniales, el Pont y la capilla en Explora y verificar la salida del mapa. [Resultados](Paseos-patrimonio-web-B01.md).
    - [x] Probar el paso del Pont del Nin en una variante aislada con dimensiones estimadas y comprobar los otros 699 tramos. [Resultados](Ensayo-Pont-B01.md).
    - [x] Abrir el Pont del Nin en la copia web y comprobar los tres ejes y los límites laterales [Resultados](Pont-web-B01.md).
    - [x] Comprobar la ida y vuelta entre el circuito principal y los otros 14 y localizar cruces restringidos. [Resultados](Enlaces-circuitos-B01.md).
  - [x] Registrar cruces de límite, barreras e itinerarios alternativos. [Registro de 89 cortes, 70 conexiones internas, dos bolardos y 34 restricciones](Barreras-B01.md). [Cruce de Lleida y dos bolardos](Bolardos-B01.md). [Trece alternativas sin cruces de ejes restringidos](Norte-B01.md#trece-alternativas-sin-cruces-de-ejes-restringidos). [Enlace sur de T2008 sin huecos cartográficos y con 4,30 m de acceso estimado](Huecos-viales-B01.md). [Aviso de llegada desde la acera en tres ensayos](Huecos-viales-B01.md#aviso-de-llegada-en-josep-llanza--30-de-diciembre-de-2026). [Comparar trazados de T2008 y ampliar la llegada](../explora/pruebas/Sur-B01.html). Quedan por validar permisos y pasos sin alternativa. [Encuentros de Cotxes, Santa Eulàlia y Sant Antoni](Encuentros-B01.md).
  - [x] Probar desde Explorar.html las 13 salidas con «Ruta a pie», registrar capturas y medir los intervalos de animación al avanzar. [Prueba inicial](Itinerarios-B01.md#salidas-desde-el-lanzador-web), [13 salidas con W inmediata](Guia-interior-B01.md#teclado-al-cerrar-el-menú) y [repetición del 31 de diciembre con 15 circuitos](Verificacion-Centrevila.md).
  - [ ] Comprobar fluidez, capturas y regresiones desde ambos lanzadores. [Prueba de Blender](Fluidez-B01.md) y [regresiones web](Verificacion-Centrevila.md). [Pasear.cmd](Inicio-CMD-B01.md) abrió la Vila y respondió a eventos simulados. [346 tramos de los 350 interiores completados en el controlador de escritorio](Marcha-escritorio-B01.md). [Parada exterior a 46 cm de la entrada de les Neus](Neus-B01.md). Faltan la entrada física y la cobertura completa.
    - [x] Recorrer desde Pasear.cmd las alternativas exteriores de Diana y les Neus con salida y regreso a la Vila. [Resultados](Revision-escritorio-B01.md).
    - [x] Abrir el paseo independiente de B01 en Blender, probar los 13 destinos y cotejar los 702 tramos con el perímetro exacto. [Resultados](Paseo-B01.md).
  - [x] Conciliar la cobertura por identificador con el acta, la guía y el seguimiento por lote. [Balance de los 13 lotes por versión](Cobertura-B01.md).
  - [x] Actualizar los 13 lotes con las pruebas del Pont y las 54 fincas candidatas. [Resultados](Cobertura-B01.md).
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 02 · Nucli Antic (B02)

**Base de trabajo:** 10 lotes y 614 referencias edificadas en el barrio. [Ficha y mapa de Nucli Antic](../atlas/fichas/B02.html)

- [ ] **Inventario y terreno.** Conciliar los 10 lotes con las fincas y los cuerpos actuales. Empezar por la Plaça de les Neus (P04), que el [atlas de estudios](../atlas/datos/estudios.csv) asigna a B01 y comparte con B02. Probar la entrada desde Centrevila y la vuelta a pie sin salto de destino. Contrastar medianeras, vuelos y escalones en las calles estrechas.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL SANTA ANNA, CL PICAPEDRERS, CL SANT MAGI. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 614 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Entrega jugable de Nucli Antic.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B02.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 03 · La Geltrú (B03)

**Base de trabajo:** 59 lotes y 1570 referencias edificadas en el barrio. [Ficha y mapa de La Geltrú](../atlas/fichas/B03.html)

- [ ] **Inventario y terreno.** Conciliar los 59 lotes con las fincas y los cuerpos actuales. Revisar el umbral de P10 y la nave de C02. Separar el núcleo histórico de los ensanches y las áreas de actividad. Comprobar el entorno del castillo y los cruces del ferrocarril.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: AV EDUARD TOLDRA, CL JOAN RICART, AV GARRAF. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 1570 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Contrastar los estudios ya anclados: Plaça dels Lledoners, Plaça del Sagrat Cor, Plaça de la Peixateria, Plaça de l'Assumpció, Plaça de la Paperera, Placeta de Marta Mata i Garriga. Revisar sus accesos desde la vía pública.
- [ ] **Sector complementario [R30 · Levante · sur](../atlas/fichas/R30.html).** Incluir 11 referencias iniciales y toda su red de caminos y carreteras. Revisar costa, accesos, infraestructura ferroviaria y piezas aisladas. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de La Geltrú.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B03, R30.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 04 · Barri de Mar (B04)

**Base de trabajo:** 30 lotes y 714 referencias edificadas en el barrio. [Ficha y mapa de Barri de Mar](../atlas/fichas/B04.html)

- [ ] **Inventario y terreno.** Conciliar los 30 lotes con las fincas y los cuerpos actuales. Abrir el cruce peatonal real de la rejilla sur del centro en Mar 03 y ensayar el itinerario Plaça de la Vila–estación de ida y vuelta sin atajos. Resolver la estación, los pasos inferiores y el paseo. Contrastar muelles, diques y cambios de cota con el límite costero.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: RB PAU, CL LLIBERTAT, PS CARME. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 714 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Contrastar los estudios ya anclados: Plaça de Gumà i Ferran, Plaça de la Terrera, Plaça Eduard Maristany, Plaça de l'1 d'Octubre, Plaça de la Concepció, Plaça de la Mediterrània, Plaça dels Boleranys, Plaça Josep Tarradellas, Plaça de la Marina, Plaça de Cal Xixu, Plaça de la Rajanta, Plaça d'Eugeni d'Ors, Far de Sant Cristòfol, Casa dels Faroners, Molí de Mar, Ermita de Sant Cristòfol, Immaculada Concepció, Estació de Vilanova i la Geltrú. Revisar sus accesos desde la vía pública.
- [ ] **Sector complementario [R20 · Centro este · sur](../atlas/fichas/R20.html).** Incluir 31 referencias iniciales y toda su red de caminos y carreteras. Revisar costa, accesos, infraestructura ferroviaria y piezas aisladas. Contrastar cada uso con el vuelo antes de clasificar. Revisar también Plaça del Port, Plaça de les Xarxaires, Llotja del Peix, Antiga nau Dradisa.
- [ ] **Entrega jugable de Barri de Mar.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B04, R20.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 05 · Plaça de la Sardana (B05)

**Base de trabajo:** 8 lotes y 161 referencias edificadas en el barrio. [Ficha y mapa de Plaça de la Sardana](../atlas/fichas/B05.html)

- [ ] **Inventario y terreno.** Conciliar los 8 lotes con las fincas y los cuerpos actuales. Usar M15 para comprobar el talud y las conexiones a ambos lados de la vía.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL JOSEP ANSELM CLAVE, CL CANIGO, AV JAUME BALMES. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 161 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Contrastar los estudios ya anclados: Plaça de Charlie Rivel, Plaça de la Sardana, Plaça de les Danses de Vilanova. Revisar sus accesos desde la vía pública.
- [ ] **Entrega jugable de Plaça de la Sardana.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B05.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 06 · Ribes Roges (B06)

**Base de trabajo:** 14 lotes y 195 referencias edificadas en el barrio. [Ficha y mapa de Ribes Roges](../atlas/fichas/B06.html)

- [ ] **Inventario y terreno.** Conciliar los 14 lotes con las fincas y los cuerpos actuales. Revisar el paseo, parque y playas por tramos. Fechar arena y línea de agua por separado.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL ALEXANDRE DE CABANYES, RD MAR MEDITERRANIA, CL JOAN D'AUSTRIA. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 195 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Contrastar los estudios ya anclados: Plaça del Consolat de Mar, Torre Blava · Espai Guinovart. Revisar sus accesos desde la vía pública.
- [ ] **Entrega jugable de Ribes Roges.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B06.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 07 · Can Marquès (B07)

**Base de trabajo:** 3 lotes y 35 referencias edificadas en el barrio. [Ficha y mapa de Can Marquès](../atlas/fichas/B07.html)

- [ ] **Inventario y terreno.** Conciliar los 3 lotes con las fincas y los cuerpos actuales. Comprobar las esquinas de las manzanas de borde y la transición de las aceras con el centro.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: RB SALVADOR SAMA, PZ SOLER I CARBONELL, AV FRANCESC MACIA. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 35 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Contrastar los estudios ya anclados: Plaça de Soler i Carbonell, Plaça del Mercat, Plaça d'Enric Cristòfol Ricart. Revisar sus accesos desde la vía pública.
- [ ] **Entrega jugable de Can Marquès.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B07.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 08 · Sant Joan (B08)

**Base de trabajo:** 19 lotes y 782 referencias edificadas en el barrio. [Ficha y mapa de Sant Joan](../atlas/fichas/B08.html)

- [ ] **Inventario y terreno.** Conciliar los 19 lotes con las fincas y los cuerpos actuales. Seguir las avenidas entre el centro y Molí de Vent. Medir retranqueos, alturas por cuerpo y patios.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL JOSEP COROLEU, CL SANT ONOFRE, AV FRANCESC MACIA. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 782 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Contrastar los estudios ya anclados: Plaça dels Pobles d'Espanya. Revisar sus accesos desde la vía pública.
- [ ] **Entrega jugable de Sant Joan.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B08.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 09 · Casernes (B09)

**Base de trabajo:** 4 lotes y 78 referencias edificadas en el barrio. [Ficha y mapa de Casernes](../atlas/fichas/B09.html)

- [ ] **Inventario y terreno.** Conciliar los 4 lotes con las fincas y los cuerpos actuales. Contrastar los equipamientos con los frentes residenciales y revisar el enlace con el casco antiguo.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL CASERNES, CL LLIMONET, PZ CASERNES. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 78 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Entrega jugable de Casernes.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B09.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 10 · L’Armanyà (B10)

**Base de trabajo:** 6 lotes y 42 referencias edificadas en el barrio. [Ficha y mapa de L’Armanyà](../atlas/fichas/B10.html)

- [ ] **Inventario y terreno.** Conciliar los 6 lotes con las fincas y los cuerpos actuales. Levantar las dos fachadas de las calles compartidas con Casernes y comprobar portales.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL MALLORCA, MS MASIA FREDERIC, CL PALLARS. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 42 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R21 · Centro este · franja media sur](../atlas/fichas/R21.html).** Incluir 454 referencias iniciales y toda su red de caminos y carreteras. Separar las áreas sin barrio, las vías, los caminos y los enlaces urbanos. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de L’Armanyà.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B10, R21.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 11 · Tacó (B11)

**Base de trabajo:** 3 lotes y 215 referencias edificadas en el barrio. [Ficha y mapa de Tacó](../atlas/fichas/B11.html)

- [ ] **Inventario y terreno.** Conciliar los 3 lotes con las fincas y los cuerpos actuales. Delimitar los accesos del norte y los cambios de uso junto a La Geltrú.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL FUENSANTA, CL VALENCIA, AV VILAFRANCA DEL PENEDES. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 215 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R22 · Centro este · franja media norte](../atlas/fichas/R22.html).** Incluir 314 referencias iniciales y toda su red de caminos y carreteras. Comprobar corredores viarios, edificaciones dispersas, cultivos y taludes. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Sector complementario [R23 · Centro este · norte](../atlas/fichas/R23.html).** Incluir 6 referencias iniciales y toda su red de caminos y carreteras. Levantar primero las crestas, torrentes, pistas y cubiertas vegetales. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de Tacó.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B11, R22, R23.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 12 · Masia Nova (B12)

**Base de trabajo:** 4 lotes y 87 referencias edificadas en el barrio. [Ficha y mapa de Masia Nova](../atlas/fichas/B12.html)

- [ ] **Inventario y terreno.** Conciliar los 4 lotes con las fincas y los cuerpos actuales. Ajustar el borde oriental al término municipal. Identificar qué fincas continúan al otro lado.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL JOSEP VERDU, CL ALBERT FERRER I SOLER, PZ JOAN MAGRIÑA. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 87 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R31 · Levante · franja media sur](../atlas/fichas/R31.html).** Incluir 0 referencias iniciales y toda su red de caminos y carreteras. Separar las áreas sin barrio, las vías, los caminos y los enlaces urbanos. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Sector complementario [R32 · Levante · franja media norte](../atlas/fichas/R32.html).** Incluir 2 referencias iniciales y toda su red de caminos y carreteras. Comprobar corredores viarios, edificaciones dispersas, cultivos y taludes. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de Masia Nova.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B12, R31, R32.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 13 · Molí de Vent (B13)

**Base de trabajo:** 18 lotes y 557 referencias edificadas en el barrio. [Ficha y mapa de Molí de Vent](../atlas/fichas/B13.html)

- [ ] **Inventario y terreno.** Conciliar los 18 lotes con las fincas y los cuerpos actuales. Revisar los pasos de ronda, jardines interiores y alturas de los bloques antes de detallar las fachadas.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: AV FRANCESC MACIA, RB ARNAU DE VILANOVA, CL MOLI DE VENT. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 557 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Entrega jugable de Molí de Vent.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B13.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 14 · L’Aragai (B14)

**Base de trabajo:** 14 lotes y 229 referencias edificadas en el barrio. [Ficha y mapa de L’Aragai](../atlas/fichas/B14.html)

- [ ] **Inventario y terreno.** Conciliar los 14 lotes con las fincas y los cuerpos actuales. Comprobar las pendientes entre parcelas, muros de cierre y accesos de garaje.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: AV TORRE DEL VALLES, CL ORENETA, CL PI. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 229 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R10 · Centro oeste · sur](../atlas/fichas/R10.html).** Incluir 138 referencias iniciales y toda su red de caminos y carreteras. Revisar costa, accesos, infraestructura ferroviaria y piezas aisladas. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de L’Aragai.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B14, R10.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 15 · La Collada - Els Sis Camins (B15)

**Base de trabajo:** 22 lotes y 1262 referencias edificadas en el barrio. [Ficha y mapa de La Collada - Els Sis Camins](../atlas/fichas/B15.html)

- [ ] **Inventario y terreno.** Conciliar los 22 lotes con las fincas y los cuerpos actuales. Separar los cambios de nivel por calle. Revisar caminos, cierres y continuidad hacia Fondo Somella.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: AV COLLADA, CL RIU SEGURA, CL RIU GUADALQUIVIR. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 1262 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R11 · Centro oeste · franja media sur](../atlas/fichas/R11.html).** Incluir 678 referencias iniciales y toda su red de caminos y carreteras. Separar las áreas sin barrio, las vías, los caminos y los enlaces urbanos. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Sector complementario [R12 · Centro oeste · franja media norte](../atlas/fichas/R12.html).** Incluir 576 referencias iniciales y toda su red de caminos y carreteras. Comprobar corredores viarios, edificaciones dispersas, cultivos y taludes. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Sector complementario [R13 · Centro oeste · norte](../atlas/fichas/R13.html).** Incluir 6 referencias iniciales y toda su red de caminos y carreteras. Levantar primero las crestas, torrentes, pistas y cubiertas vegetales. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de La Collada - Els Sis Camins.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B15, R11, R12, R13.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 16 · Fondo Somella (B16)

**Base de trabajo:** 13 lotes y 394 referencias edificadas en el barrio. [Ficha y mapa de Fondo Somella](../atlas/fichas/B16.html)

- [ ] **Inventario y terreno.** Conciliar los 13 lotes de Fondo Somella con las fincas y los cuerpos actuales. Comprobar las rasantes y los extremos de calle contra la ortofoto. Separar solares de viviendas.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL AGRICULTURA, CL ESTACA, CL FALÇ. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 394 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Entrega jugable de Fondo Somella.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B16.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 17 · Santa Maria (B17)

**Base de trabajo:** 12 lotes y 267 referencias edificadas en el barrio. [Ficha y mapa de Santa Maria](../atlas/fichas/B17.html)

- [ ] **Inventario y terreno.** Conciliar los 12 lotes con las fincas y los cuerpos actuales. Contrastar las urbanizaciones de poniente con el límite municipal y verificar accesos y taludes.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL MELIES, CL MAGNOLIES, PS SALZES. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 267 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R01 · Poniente · franja media sur](../atlas/fichas/R01.html).** Incluir 218 referencias iniciales y toda su red de caminos y carreteras. Separar las áreas sin barrio, las vías, los caminos y los enlaces urbanos. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Sector complementario [R02 · Poniente · franja media norte](../atlas/fichas/R02.html).** Incluir 120 referencias iniciales y toda su red de caminos y carreteras. Comprobar corredores viarios, edificaciones dispersas, cultivos y taludes. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Sector complementario [R03 · Poniente · norte](../atlas/fichas/R03.html).** Incluir 8 referencias iniciales y toda su red de caminos y carreteras. Levantar primero las crestas, torrentes, pistas y cubiertas vegetales. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de Santa Maria.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B17, R01, R02, R03.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

### Fase 18 · Prat de Vilanova (B18)

**Base de trabajo:** 6 lotes y 102 referencias edificadas en el barrio. [Ficha y mapa de Prat de Vilanova](../atlas/fichas/B18.html)

- [ ] **Inventario y terreno.** Conciliar los 6 lotes con las fincas y los cuerpos actuales. Revisar el frente de costa, accesos a la playa y barreras ferroviarias. Comprobar el borde con el término vecino.
- [ ] **Calles y carreteras.** Levantar toda la red del perímetro y sus cruces. Empezar el contraste con los ejes que figuran en las direcciones del atlas: CL AIGUAMOLLS, CL FITORA, CL GAVINES. Verificar por geometría las carreteras y vías sin portales, incluidas las que atraviesan el límite.
- [ ] **Edificios y patrimonio.** Conciliar las 102 referencias iniciales, completar todos sus exteriores y verificar el catálogo patrimonial del barrio.
  - [ ] Localizar el patrimonio por parcela y dirección. El atlas no aporta estudios anclados en este barrio. Registrar los resultados de la consulta y modelar todos los bienes identificados.
- [ ] **Sector complementario [R00 · Poniente · sur](../atlas/fichas/R00.html).** Incluir 18 referencias iniciales y toda su red de caminos y carreteras. Revisar costa, accesos, infraestructura ferroviaria y piezas aisladas. Contrastar cada uso con el vuelo antes de clasificar.
- [ ] **Entrega jugable de Prat de Vilanova.** Completar las cinco tareas comunes, probar los accesos y publicar la versión acumulativa con el acta de cobertura de B18, R00.
- [ ] **Verificación final del entregable.** Validar la versión entregada contra las cinco tareas comunes, revisar todas las subtareas y adjuntar el acta de cierre.

## Control de cobertura municipal

El reparto comprende 18 barrios, 15 sectores complementarios, 811 lotes de trabajo y 10.844 referencias edificadas de partida. Para cerrar la última fase, conciliar los 33 códigos con las entregas y recorrer los enlaces entre barrios, los accesos rurales y los pasos sobre o bajo infraestructuras. En cada entrega anterior, los límites con futuras fases se registran para volver a probarlos al incorporar el otro lado. [Atlas territorial](../atlas/datos/atlas.json) · [Guía que debe registrar cada ampliación](Juego-web.md)



