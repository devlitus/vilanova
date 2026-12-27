# Centrevila · Vistas oblicuas de Casa Freixedes y Casa Bolet

**27 de diciembre de 2026.** El controlador de Explora completó seis idas y sus regresos desde la Plaça de la Vila. Las cuatro vistas de Casa Freixedes cubren sus cinco módulos y las dos esquinas. Las de Casa Bolet miran al centro de la fachada desde lados opuestos. En las veinte visuales en planta, la primera huella alcanzada pertenece a la finca buscada.

Estas pruebas amplían las [vistas frontales](Observacion-B01.md). Sirven para revisar la torre y la tribuna descritas en el [contraste patrimonial](Patrimonio-B01.md). La comprobación geométrica en planta no determina si se han representado esos elementos en altura.

| Vista | Objetivo | Cámara X, Y (m) | Distancia al objetivo | Marcha por sentido | Pasos por sentido |
|---|---|---|---:|---:|---:|
| A-23-1 | Esquina de los módulos 4 y 5 | −15,00 / 324,50 | 7,07 m | 380,34 m | 7.621 |
| A-23-2 | Esquina de los módulos 1 y 2 | −14,75 / 291,50 | 7,00 m | 411,59 m | 8.246 |
| A-23-3 | Centro del módulo 3 | −17,50 / 316,75 | 6,75 m | 383,59 m | 7.686 |
| A-23-4 | Centro del módulo 1 | −29,25 / 291,75 | 7,02 m | 419,34 m | 8.401 |
| A-72-1 | Centro del módulo 1 desde el norte | 47,25 / 226,50 | 4,96 m | 319,95 m | 6.411 |
| A-72-2 | Centro del módulo 1 desde el sur | 49,75 / 217,50 | 4,99 m | 331,45 m | 6.641 |

Casa Freixedes pertenece al lote T2011 y Casa Bolet al T2111. Los módulos siguen el orden de cada finca en `explora/datos/frentes.json`. En Casa Bolet la cámara se mantiene dentro de B01. Las dos vistas forman ángulos de 69,3° y 70,3° con la perpendicular a la fachada. Aunque aumenta la distancia horizontal al centro del módulo, la separación perpendicular del muro sigue siendo de 1,75 y 1,69 m.

## Comprobaciones

- **Cámaras.** Se buscaron celdas libres de la capa viaria de 25 cm dentro del barrio y en el lado exterior de las fachadas. En las esquinas se exigió que los extremos de ambos módulos coincidieran a menos de 1 mm y que la cámara estuviera del lado exterior de ambos. La orientación vertical apunta a 4,7 m por encima del ojo en A-23 y a 3,5 m en A-72. Son alturas de encuadre elegidas para inspección.
- **Visibilidad.** En cada esquina se lanzaron dos visuales por pared, a 0,55 y 1,80 m del vértice. En las otras vistas se comprobó el centro y un punto a cada lado. Se descartaron cruces con otros módulos y celdas ocupadas hasta el margen de la pared. Este margen corresponde a 80 cm perpendiculares, con un máximo de 2,60 m sobre el rayo. Se comprobó el segmento completo con las huellas del atlas y se prolongó 25 cm para identificar el primer contacto. La diferencia máxima entre el objetivo y ese contacto fue de 2,91 cm. Esta comparación entre geometrías del proyecto no mide la precisión en calle.
- **Marcha.** Desde los puntos de [aproximación anteriores](Accesos-B01.md) se buscaron enlaces a cada cámara por celdas contiguas de la capa viaria. Cada ida completa desde P01 y el regreso inverso se ensayaron con `walk` en pasos de hasta 5 cm, sin recolocar al jugador. Los 12 trayectos sumaron 4.492,55 m y 90.012 pasos sin colisiones. El mayor salto de cota fue de 3,51 mm. Todas las posiciones al final de cada paso fueron libres y quedaron en B01. Se acumularon 4,90 m de pasos terminados fuera de la capa viaria en los itinerarios completos. Los permisos reales y los umbrales siguen pendientes.

## Reproducción local

Con los datos locales de [observación](Observacion-B01.md), ejecutar `node trabajo/vistas_b01.mjs --oblicuas`. El [script](../trabajo/vistas_b01.mjs) guarda en `explora/pruebas/oblicuas-b01.json` los seis identificadores, las posiciones, los ángulos de cámara en radianes, las visuales, los contactos y las rutas con resultados por sentido. La ejecución sin esa opción sigue generando únicamente `observacion-b01.json`.

## Resultado visual en Chrome

Al ejecutar `node app/proyecto/pruebas/marcha-chrome-b01.mjs --oblicuas`, el controlador compilado reprodujo los doce recorridos. Coincidieron con Node el número de pasos, las distancias y el salto máximo por sentido. El ensayo arranca cada sentido por separado y coloca la cámara en cada destino para dos tomas de 960 × 540. Las segundas tomas elevan la mirada a 1,04 radianes. Las capturas y el registro `oblicuas.json` quedan en la carpeta local `explora/pruebas/chrome-b01/`.

En Casa Freixedes se distingue la cornisa en las vistas 1 y 4. En la segunda, un toldo del edificio opuesto tapa parte de la esquina. La tercera permite ver la sucesión de balcones por Montserrat. Ninguna de las ocho imágenes muestra una torre reconocible por encima de la cornisa. Una torre retranqueada podría quedar oculta desde estas posiciones.

En Casa Bolet, las cuatro tomas muestran el vuelo de la losa y la barandilla desde ambos lados. No permiten identificar una tribuna cerrada. La distancia al muro limita la lectura de la planta superior incluso mirando hacia arriba. Para decidir si cada elemento existe en la entrega hay que examinar también su geometría.
