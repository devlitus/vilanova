# Centrevila · Cinco paseos por el patrimonio en Explora

**1 de enero de 2027.** Abre `explora/Explorar.html`, pulsa **B** y despliega **Patrimonio · 5 paseos desde la Vila**. Elige **Ruta a pie** si estás en el punto de partida. Desde otro punto, **Salir desde la Vila** te devuelve al inicio antes de activar la guía. Cada recorrido empieza en la Plaça de la Vila.

| Ficha | Parada exterior | Calle de llegada | Ida |
|---|---|---|---:|
| A-31 | Teatre Principal | Rambla Principal | 279,29 m |
| A-62 | Capella de Sant Sebastià | Carrer de Sant Sebastià | 92,22 m |
| A-64 | Can Jenaro Ferrer i Vidal | Carrer de Sant Joan | 176,25 m |
| A-66 | Casa Escofet | Carrer de Sant Gregori | 291,42 m |
| A-76 | Casa Boix o Can Jaumet | Carrer dels Caputxins | 117,84 m |

Avanza con **W** y gira con el ratón. **M** abre el mapa y **Esc** lo cierra. Con el mapa cerrado, **Esc** cancela la ruta. El menú y la guía redondean los metros hacia arriba. Si te alejas más de 2 m del trazado, la guía pide que retomes las marcas doradas. Al detectar la llegada a menos de 80 cm de la parada, el juego detiene la marcha y orienta la cámara hacia el frente.

Las [cinco paradas](Accesos-catalogo-B01.md) están a 1,50 m de la huella catastral. Los umbrales, el acceso público y la accesibilidad física siguen pendientes de comprobación. En Sant Sebastià 7B se ha modelado la [fachada de la capilla](Capilla-web-B01.md). Las otras cuatro paradas identifican el frente de aproximación y conservan sus representaciones previas. En el recorrido libre también puedes cruzar el [Pont del Nin](Pont-web-B01.md) desde Sant Antoni o desde la Plaça Llarga.

## Comprobaciones de la versión combinada

Se usó Chrome 159.0.8154.113 sin ventana visible. La [prueba del menú](../app/proyecto/pruebas/paseos-patrimonio-b01.mjs) abrió el HTML local, comprobó el menú a 390 y 1.280 píxeles de ancho y arrancó las cinco rutas. Al cerrar el mapa con Esc, una pulsación inmediata de W permite avanzar. Si ya se caminaba al abrirlo, el cierre por sí solo deja al jugador quieto. El juego limpia las teclas al cancelar el diálogo y evita borrarlas de nuevo cuando llega el evento de cierre diferido.

En una segunda carga, una sonda en memoria recorrió las cinco líneas con el controlador del juego. Comprobó la distancia, las llegadas y la orientación, además del aviso de desvío y la recuperación en A-31. Las capturas actualizan el rótulo de calle y el minimapa desde la posición final. La [prueba de ida y vuelta](../app/proyecto/pruebas/verificar-marcha-b01.mjs) completó 38.338 pasos de hasta 5 cm y 1.914,03 m entre los diez trayectos. La capa viaria presenta pequeñas discontinuidades junto al origen que se detallan en el [ensayo de accesos](Accesos-catalogo-B01.md).

La [regresión de marcha](../app/proyecto/pruebas/marcha-chrome-b01.mjs) detectó los seis cambios previstos en el Pont entre 1.454 comparaciones. Se completaron 14 circuitos con 1.332 recorridos de tramo, 98 trayectos de las 49 fincas del catálogo anterior y las 13 rutas de lote de ida y vuelta. El cruce del Pont con W y giro automático midió 48,759 m por sentido. La capilla conservó los 3.692 pasos de ida y vuelta al comparar las dos geometrías. Son pruebas automatizadas del paseo web de Explora.

El HTML local superó 13 salidas al cerrar el menú y otras 13 con W inmediata. Los dos ensayos registraron una mediana de 10 ms entre fotogramas, un percentil 95 de 10,1 ms y un máximo de 30 ms en Chrome sin ventana. Estas mediciones cubren únicamente el arranque de la marcha. La prueba complementaria de T2008 mantuvo el aviso de llegada con los tres pasos de tiempo ensayados. Se comprobaron también las cinco aproximaciones a portales y los trece itinerarios de pavimento en ambos sentidos.

La reversión en una copia aislada recuperó todos los archivos originales, incluidos los valores SHA-256 del lanzador y el paquete anterior. Tras esa prueba se instaló la versión combinada y se comprobaron de nuevo los archivos de destino.

## Repetición y restauración local

El [compilador](../trabajo/compilar_patrimonio_b01.mjs) parte de la versión previa de Explora, sus datos locales y `explora/pruebas/accesos-catalogo-b01.json`. Usa Python con NumPy, Node, Chrome y las dependencias de `app/proyecto`. Conserva los originales en `explora/pruebas/patrimonio-web-b01/original/`. Los tres archivos `datos/base.js`, `datos/barrio.js` y `datos/frentes.json` mantienen sus valores SHA-256. El juego web carga `base-web-b01.js` y `barrio-web-b01.js`.

Para repetir la preparación desde la versión previa, ejecuta desde la raíz en PowerShell. Si la versión combinada ya está instalada, omite la primera orden y usa la copia de prueba existente.

```powershell
node trabajo/compilar_patrimonio_b01.mjs --preparar
node app/proyecto/pruebas/paseos-patrimonio-b01.mjs --candidata
$env:EXPLORA_JUEGO_B01 = 'explora/pruebas/patrimonio-web-b01/candidata'
node trabajo/probar_capilla_web_b01.mjs
node app/proyecto/pruebas/marcha-chrome-b01.mjs --pont --interior --patrimonio --revisado --circuitos
node app/proyecto/pruebas/lanzadores-b01.mjs
node app/proyecto/pruebas/salidas-b01.mjs --inmediata
node app/proyecto/pruebas/salidas-b01.mjs
Remove-Item Env:EXPLORA_JUEGO_B01
```

Antes de instalar, `node trabajo/compilar_patrimonio_b01.mjs --ensayar` aplica y revierte los cambios sobre una copia aislada de los archivos afectados. El resultado se guarda en `explora/pruebas/patrimonio-web-b01/reversion.json`. La opción `--instalar` exige esa comprobación, los resultados de Chrome y la coincidencia entre las fuentes y el paquete recompilado. Para volver a la versión previa, `node trabajo/compilar_patrimonio_b01.mjs --restaurar` verifica el respaldo y rechaza cambios ajenos en los archivos afectados. Conserva los dos paquetes web retirados en el directorio de pruebas.

| Paquete | SHA-256 |
|---|---|
| `juego.js` anterior | `897e75de9c219fbcb5af60c47afa77e936d30633b166323656bcebfa83080a23` |
| `juego.js` combinado | `d3ff488d6cef8f971b692e4242a5befc1fa15f77d818a9e11cec0542ffacda2b` |
| `base-web-b01.js` | `68b2d90c45921b64b1a870dc59fe3b1b9a727bfad84d48c00633889de7076ad4` |
| `barrio-web-b01.js` | `91c035247a03857a942feaf23bd0c38a9975fa02d1cda5aec445e9232b13c9f8` |
