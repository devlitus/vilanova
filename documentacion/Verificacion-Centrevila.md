# Centrevila · Verificación de B01

**27 de diciembre de 2026.** El responsable del proyecto confirma que B01 está implementado. El inventario da cuenta de las 953 referencias del atlas. Queda por identificar y probar la versión jugable que reúne el barrio completo.

## Inventario y modelos

| Comprobación | Resultado |
| --- | --- |
| Atlas y fachadas | Al cruzar `edificios.csv` y `Frentes.csv` por referencia y lote, los 2.074 tramos corresponden a 948 fincas. Los recuentos coinciden con `Cobertura.csv` en los 13 lotes, incluidos dos sin fincas asignadas. |
| Cinco fincas sin frente modular | `Revision.csv` documenta cuatro con modelos propios y una interior de manzana. La asignación de los cinco tipos de fachada es interpretativa. |
| Locales | De los 302 registros de `propuesta027.js`, 300 coinciden con un frente por referencia y coordenadas, incluidos los 15 de `anclajes027.csv`. Dos usan anclajes bajo porches. La propuesta no acredita su publicación. |
| Bibliotecas | Blender 5.3.1 abrió `Centrevila.blend`, `Locals.blend` y `Circol.blend` con 25, 8 y 26 mallas respectivamente. |

## Paseo central y entrega del barrio

`Pasear.cmd` abre `Vilanova - Paseo.blend` y ejecuta `trabajo/iniciar.py`. En segundo plano, la escena cargó 1.268 objetos sin bibliotecas enlazadas. Las seis plazas están conectadas por celdas transitables contiguas en la rejilla de 25 cm. En cada plaza, el controlador avanzó 45 cm en cada dirección de W, A, S y D al simular diez pasos de 25 ms por tecla. La prueba excluyó la interfaz y el rendimiento visual.

El paseo central y `app/Vilanova.html` cubren 500 × 500 m. El inventario histórico registra `Explorar.html` hasta la entrega 02.6, pero falta `explora/Explorar.html` en la copia revisada. Para cerrar la verificación de B01 hay que localizar la distribución completa, confirmar qué modelos carga y recorrer sus calles y accesos desde el lanzador correspondiente.

## Pruebas web del centro

Las 30 rutas dirigidas entre las seis plazas superaron la prueba de transitabilidad. También pasaron los controles de movimiento diagonal, desplazamiento lateral y colisión frontal. En Chrome se comprobó el inicio de una ruta a pie, las cámaras, la luz, el viaje entre destinos, la información histórica, el mapa, la ayuda y los controles en vista táctil simulada. La compilación reprodujo el HTML probado. Quedan fuera de esta prueba el recorrido íntegro de cada ruta en el navegador y la comprobación en un teléfono físico.
