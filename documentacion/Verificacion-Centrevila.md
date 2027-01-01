# Centrevila · Verificación de B01

**27 de diciembre de 2026.** El responsable del proyecto confirma que B01 está implementado. El inventario da cuenta de las 953 referencias del atlas. Se ha recuperado y probado la versión web de trabajo. La revisión de campo sigue abierta.

## Verificaciones del 1 de enero de 2027

El contraste de las 13 fichas pendientes identificó cinco fincas adicionales dentro de B01 y descartó ocho exteriores. El cruce del 31 de diciembre abarca ahora 51 fichas y 54 fincas candidatas entre las 59 fichas históricas seleccionadas. Falta validar los exteriores y el inventario vigente. [Ver comprobaciones](Catalogo-revisado-B01.md).

En las cinco fincas adicionales, Chrome completó diez trayectos y 1.914,03 m sin colisiones. Las llegadas se sitúan a 1,50 m del borde catastral. En la capilla y Can Jenaro la referencia sitúa el inmueble, sin identificar su umbral. [Ver comprobaciones](Accesos-catalogo-B01.md).

La revisión de 15 vistas en escritorio detectó una fachada residencial en Sant Sebastià 7B y escaparates repetidos en Casa Escofet y Casa Boix. La presencia de volumen no demuestra fidelidad. Falta comparar la representación en Explora. [Ver comprobaciones](Vistas-catalogo-B01.md).

La variante aislada de Sant Antoni permitió recorrer 48,759 m por sentido con los dos arcos y la bóveda modelados. Las dimensiones son estimaciones. El paso sigue cerrado en la aplicación web y en el paseo estándar. [Ver comprobaciones](Ensayo-Pont-B01.md).

En la web de prueba el Pont del Nin permite recorrer 48,759 m en cada sentido. La comparación de 1.454 marchas confirmó las seis mejoras previstas y ningún otro cambio de resultado. Las dimensiones siguen estimadas. [Ver comprobaciones](Pont-web-B01.md).

La portada de A-62 reproduce el arco, el óculo y la espadaña con medidas estimadas. En Chrome se comprobaron tres encuadres y 184,435 m de ida y vuelta sin bloqueos. [Ver comprobaciones](Capilla-web-B01.md).

Se abrió la entrega local d3ff488d en Chrome. Pasaron los cinco paseos, los 13 arranques inmediatos, las guías de lote, los 14 circuitos y la comparación de 1.454 marchas. También se recorrieron el enlace de Cotxes, los rodeos exteriores de Diana y Sant Antoni y cinco aproximaciones a portales. La prueba de restauración se hizo en una copia. [Ver comprobaciones](Paseos-patrimonio-web-B01.md).

El contraste del juego instalado y las tablas de B01 verificó 676 ejes directos, 21 desvíos y cinco tramos pendientes entre sus extremos. Se conciliaron las 13 filas locales de seguimiento y las 54 candidatas. [Ver comprobaciones](Cobertura-B01.md).

## Verificaciones del 31 de diciembre de 2026

### Lanzadores web

En Chrome 159.0.8154.113 sin interfaz, con un Ryzen 7 5800X y ventana de 1280 × 720, se abrieron los dos HTML locales. El indicador de distancia bajó de 75 a 74 m en Vilanova y de 597 a 596 m en Explora. Ambos cargaron sin errores registrados. Se guardaron dos capturas de cada versión y una por cada salida de lote en la carpeta local `explora/pruebas/lanzadores`.

En Explora, al pulsar W sintética inmediatamente después de elegir «Ruta a pie», la distancia disminuyó 4 m en cada uno de los 13 lotes sin retrocesos. Se registraron 2.536 intervalos de animación, con mediana de 10 ms, percentil 95 de 10,1 ms y máximo de 40 ms. La muestra mide el inicio del paseo y depende de la carga del equipo. No acredita la respuesta de un teclado físico.

El paquete `juego.js` con SHA-256 `897e75de9c219fbcb5af60c47afa77e936d30633b166323656bcebfa83080a23` reprodujo las 1.454 comparaciones sin diferencias. Los 15 circuitos sumaron 1.326 recorridos dirigidos y las 13 idas y vueltas de la guía sumaron 9.081,34 m. Cotxes conectó con Santa Eulàlia. **Sant Antoni siguió bloqueado en los dos sentidos**. La prueba independiente del módulo de guía completó 208 recorridos, 1.280.260 pasos y 52 actualizaciones.

Para repetir desde la raíz con los datos locales de B01, ejecutar en orden

```powershell
python trabajo/cobertura_b01.py
node trabajo/verificar_guia_b01.mjs
node app/proyecto/pruebas/lanzadores-b01.mjs
node app/proyecto/pruebas/marcha-chrome-b01.mjs --circuitos --interior
node app/proyecto/pruebas/salidas-b01.mjs --inmediata
```

### Recorridos y accesos

En el paseo central de Blender, las alternativas exteriores de Diana y les Neus sumaron 1.158,481 m sin colisiones con el controlador simulado. Los cuatro ejes originales continúan pendientes. [Ver comprobaciones](Revision-escritorio-B01.md).

El ensayo patrimonial reduce de 318,66 a 64,26 m la distancia acumulada fuera de la capa viaria. Solo quedan intervalos en P01 y en las llegadas A-18 y A-68. Los desvíos mantienen los 49 destinos y no se han incorporado al juego. [Ver comprobaciones](Desvios-patrimonio-B01.md).

En las 26 subparcelas se distinguen dos porches, cinco cobertizos y 19 rótulos indeterminados. En Hospital el lindero y la huella construida son referencias diferentes. En la Vila los seis centros de arco quedan entre 2,37 y 2,53 m del polígono catastral. Estas distancias no miden anchuras libres ni desniveles. [Ver comprobaciones](Comprobaciones-campo-B01.md).

En los 14 enlaces entre circuitos, 11 evitan los ejes restringidos y tres cruzan la Bomba. El Ayuntamiento describe un paseo por la Bomba y un control de matrículas en esa calle. Falta comprobar los tres giros hacia Corralets. Los 28 trayectos completaron 1.163,60 m sin colisiones. Quedan 109,19 m acumulados de pasos terminados fuera de la capa viaria. [Ver comprobaciones](Enlaces-circuitos-B01.md).

El nuevo lanzador de prueba de Centrevila recorre 647 tramos entre sus extremos originales. Otros 47 funcionan al situar el extremo 1 mm hacia dentro desde la intersección con el límite. Siguen incompletos dos tramos peatonales, tres de acceso estimado y tres restringidos. El modelo usa recursos locales de Explora y mantiene aparte los estudios de plazas. [Ver comprobaciones](Paseo-B01.md).

## Inventario y modelos

| Comprobación | Resultado |
| --- | --- |
| Atlas y fachadas | Al cruzar `edificios.csv` y `Frentes.csv` por referencia y lote, los 2.074 tramos corresponden a 948 fincas. Los recuentos coinciden con `Cobertura.csv` en los 13 lotes, incluidos dos sin fincas asignadas. |
| Cinco fincas sin frente modular | `Revision.csv` documenta cuatro con modelos propios y una interior de manzana. La asignación de los cinco tipos de fachada es interpretativa. |
| Locales | De los 302 registros de `propuesta027.js`, 300 coinciden con un frente por referencia y coordenadas, incluidos los 15 de `anclajes027.csv`. Dos usan anclajes bajo porches. La propuesta no acredita su publicación. |
| Bibliotecas | Blender 5.3.1 abrió `Centrevila.blend`, `Locals.blend` y `Circol.blend` con 25, 8 y 26 mallas respectivamente. |

## Paseo central y entrega del barrio

`Pasear.cmd` abre `Vilanova - Paseo.blend` y ejecuta `trabajo/iniciar.py`. En segundo plano, la escena cargó 1.268 objetos sin bibliotecas enlazadas. Las seis plazas están conectadas por celdas transitables contiguas en la rejilla de 25 cm. En cada plaza, el controlador avanzó 45 cm en cada dirección de W, A, S y D al simular diez pasos de 25 ms por tecla. La prueba excluyó la interfaz y el rendimiento visual.

El paseo central y `app/Vilanova.html` cubren 500 × 500 m. La [prueba del controlador de escritorio](Marcha-escritorio-B01.md) del 29 de diciembre de 2026 cubrió los 350 ejes interiores. De ellos, 334 pasaron directamente, 12 por desvío y cuatro quedaron bloqueados en algún extremo. Otros 16 tramos son parciales y 336 quedan fuera del recorte. El ensayo se hizo en Blender sin interfaz.

## Centrevila recuperada el 27 de diciembre de 2026

La carpeta histórica de trabajo contenía una revisión posterior al ZIP 02.6. Se recuperaron 235 archivos con comprobación SHA-256, sin sustituir el paseo central. En la copia local, abrir [Explorar.html](../explora/Explorar.html) y pulsar **B**. El ZIP de prueba local de 57 archivos superó la revisión de integridad. Tras extraerlo en una carpeta temporal, Chrome abrió el paseo y mostró la ruta de 599 m a Sant Josep.

- Los 2.074 frentes de los datos web coinciden con la tabla de fachadas. Las 302 ubicaciones comerciales tienen ruta hasta la Vila. La prueba en vista móvil desde El Rebost a la Biblioteca pasó. Las ubicaciones reales requieren contraste independiente.
- Chrome abrió las 14 vistas de llegada, incluidos los 13 lotes. La prueba de navegación calculó 60 rutas. El [circuito](../explora/pruebas/marcha-b01.csv) simuló la marcha en 21 pares de ida y vuelta con el controlador del juego. Completó 11.853,97 m sin bloqueos. Hubo 22 pasos con deslizamiento en 13 trayectos. El mayor cambio de cota del modelo por paso fue 1,12 cm. La distancia final al destino fue como máximo 23,35 cm por el redondeo de la rejilla.
- Para reproducir las comprobaciones desde `explora`, ejecutar con Node los scripts de `taller` en orden, `rutas.mjs`, `verificar-centrevila.mjs`, `control-locales.mjs`, `marcha-b01.mjs`, `test-b01.mjs` y `test-locales.mjs Biblioteca Rebost`. El circuito cubre los puntos de llegada y no certifica cada calle.
- Siguen pendientes los umbrales de la Vila, el encuentro del muro de Mas de l’Artís con Hospital, 26 cuerpos y 39 ubicaciones comerciales del [registro de incidencias](../explora/Pendientes-B01.csv). Hace falta evidencia para contrastar la realidad a pie de calle. El barrio continúa en verificación.

## Pruebas web del centro

Las 30 rutas dirigidas entre las seis plazas superaron la prueba de transitabilidad. También pasaron los controles de movimiento diagonal, desplazamiento lateral y colisión frontal. En Chrome se comprobó el inicio de una ruta a pie, las cámaras, la luz, el viaje entre destinos, la información histórica, el mapa, la ayuda y los controles en vista táctil simulada. La compilación reprodujo el HTML probado. Quedan fuera de esta prueba el recorrido íntegro de cada ruta en el navegador y la comprobación en un teléfono físico.

## Inventario viario por lote · 27 de diciembre de 2026

El [control de intersecciones](../trabajo/inventario_red_b01.py) cruzó los 355 identificadores de la tabla local `explora/taller/calles-B01.csv` con los 13 polígonos del atlas en EPSG 25831. Los 355 aparecen en el resultado. Una vía puede pasar por varios lotes. De las 462 relaciones registradas, 331 corresponden a ejes, 69 a áreas peatonales y 62 a contactos del ancho modelado sin longitud de eje interior. El detalle local queda en `explora/pruebas/red-lotes-B01.csv`.

Las etiquetas proceden de los extractos locales de [OpenStreetMap](https://www.openstreetmap.org/copyright) y se conservan sin inferir permisos. En 436 relaciones faltan tanto `foot` como `access`. Las otras 26 incluyen una etiqueta general de acceso. Queda por subdividir los recorridos en los cruces, contrastar las restricciones y comprobar la marcha. El recuento cubre la tabla del juego y por sí solo no acredita todas las vías reales.
## Recursos de los lanzadores web · 27 de diciembre de 2026

El [ensayo en Chrome](../app/proyecto/pruebas/lanzadores-b01.mjs) abrió cada HTML local a 1280 × 720, activó la guía, mantuvo W hasta reducir la distancia y guardó las capturas y los tiempos en `explora/pruebas/lanzadores`. Se midieron 40 intervalos consecutivos de animación tras descartar los dos primeros. Chrome 159.0.8154.113 en modo sin ventana, Ryzen 7 5800X.

| Entrada | Carga hasta mostrar los controles | Ruta antes y después | Mediana de intervalo | Percentil 95 |
| --- | ---: | ---: | ---: | ---: |
| `app/Vilanova.html` | 1,316 s | 75 → 74 m | 10 ms | 10,1 ms |
| `explora/Explorar.html` | 2,341 s | 599 → 598 m | 10 ms | 10,1 ms |

El primer HTML carga internamente la rejilla, el centro, el personaje y el relieve, según el [compilador](../app/proyecto/herramientas/compilar.mjs). No solicitó archivos externos. El segundo cargó el estilo, el plano, el programa y los paquetes de negocios, base, P01, barrio, tipos de fachada, locales, cine, mobiliario y mar. En el menú B se contaron 14 opciones de viaje, el eje peatonal y los 13 lotes. La prueba controla los recursos de inicio y una marcha breve. No acredita todas las calles ni mide la fluidez sostenida del juego.

Para contrastar estas dos versiones con los cuatro lanzadores de Windows, ver el [informe de escritorio](Escritorio-B01.md). La distribución ampliada comprobada corresponde a Explora. La escena de escritorio central solo se solapa con ocho lotes.

## Regresión de los controles · 27 de diciembre de 2026

La repetición de `pruebas/rutas.mjs` y `pruebas/navegador.mjs` en la aplicación central confirmó 30 rutas, controles laterales y diagonales, colisión frontal, mapa, marcha de 75 a 73 m restantes, cámaras, luz, viaje, historia, ayuda y vista táctil simulada. En Explora, `taller/test-b01.mjs` abrió la guía hacia Sant Josep, el mapa, Caputxins y los 13 puntos de llegada y volvió a abrir los paseos a 390 × 844. Las capturas son de llegadas por salto. La [simulación por eje](Marcha-B01.md) prueba la marcha por separado. En Blender se midió la [fluidez en las seis plazas](Fluidez-B01.md).

## Conciliación de la entrega por identificador · 27 de diciembre de 2026

La [tabla de cobertura](Cobertura-B01.md), la [guía](Juego-web.md) y las 13 filas B01 del seguimiento local distinguen el recorte central de Explora. El control por identificador concilia 953 referencias, 2.074 frentes, 59 fichas históricas contrastadas, 66 incidencias de la revisión inicial, 702 tramos y 209 cruces. En el recorte común del escritorio y la web central caben 350 ejes completos, 16 parcialmente y 336 quedan fuera. Explora permite seleccionar los 13 puntos de lote. El resultado de marcha individual deja ocho tramos sin conexión acreditada entre sus extremos.

Se completaron [148 pruebas de continuidad](Barreras-B01.md) en el controlador web sin recolocar al jugador entre segmentos. [Chrome reprodujo las 148 marchas y se renderizó en primera persona el rodeo de Diana](Barreras-B01.md#continuidad-en-el-juego-compilado). El [Pont del Nin](Sant-Antoni-B01.md) solo se atravesó en una prueba aislada que cambió la rejilla en memoria. Siguen pendientes la validación física de los pasos, los accesos patrimoniales, las dimensiones libres y la verificación completa del entregable. No se ha aprobado ni enlazado ningún lote. En el [ensayo desde la Vila](Itinerarios-B01.md) se completaron diez enlaces ordinarios y uno ampliado. La guía original salía del perímetro en cinco itinerarios y recortaba pasos en siete. Tras la corrección se comprobaron las 13 idas y vueltas sin esos fallos. [Guía corregida en los 13 destinos desde la Vila](Guia-interior-B01.md).

El 28 de diciembre, [los ensayos del norte](Norte-B01.md) completaron las dos conexiones restantes por el lateral del Carrer de Sant Josep. El controlador web recorrió las 13 idas y 13 vueltas dentro de B01, con 10.942,24 m acumulados. Este control de llegada es independiente de la cobertura por tramo y del enrutamiento automático.

## Comparación de las tres versiones · 29 de diciembre de 2026

La [comparativa por identificador](Marcha-web-central-B01.md) deja 344 tramos con ida y vuelta sin colisiones entre los mismos extremos en los tres controladores. De ellos, 204 son peatonales, 118 tienen acceso estimado y 22 figuran como restringidos. En el paseo central se ha comprobado el [rodeo de Diana](Diana-escritorio-B01.md) y una [aproximación exterior a la parroquia](Neus-B01.md). Ninguno de estos ensayos convierte en transitable el interior de la galería o el umbral ocupado.

En Explora se probó un [rodeo de Sant Antoni](Sant-Antoni-B01.md#rodeo-exterior-verificado-en-chrome), cinco [llegadas revisadas a portales](Aproximaciones-portales-B01.md) y [trece alternativas que evitan ejes restringidos](Norte-B01.md#trece-alternativas-sin-cruces-de-ejes-restringidos). La [alternativa corregida de T2008](Huecos-viales-B01.md) elimina los 14,047 m sin cobertura de la línea anterior. De los 99,95 m del enlace sur, 4,302 m siguen con acceso estimado. En [tres ensayos de la última recta](Huecos-viales-B01.md), la guía reconoció el destino desde la banda de la acera. La marcha continua hasta esa parada y el regreso sumaron 1.027 m sin colisiones. La [revisión del Foment](Accesos-B01.md#revisión-del-foment) amplía el ensayo de patrimonio a 49 fincas y 98 trayectos comprobados en Chrome. Tras ajustar el [giro de Llarga 1](Accesos-B01.md#último-giro-de-can-font), las 98 líneas están dentro del barrio. Quedan 318,66 m acumulados con final de paso fuera de la capa viaria. La entrega completa sigue pendiente.
