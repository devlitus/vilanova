# Centrevila · Recorrido continuo desde Pasear.cmd

El 31 de diciembre de 2026, [Pasear.cmd](../Pasear.cmd) abrió el paseo central en Blender 5.3.1. Desde la Plaça de la Vila se recorrieron **1.158,481 m en 25.786 pasos sin colisiones**, sin saltos ni reinicios. Se volvió a la Vila tras cada circuito. Se probaron las alternativas exteriores de [Diana](Diana-escritorio-B01.md) y [les Neus](Neus-B01.md). **Los cuatro tramos originales siguen incompletos** en el [balance de 346 de 350 interiores](Marcha-escritorio-B01.md).

| Recorrido | Ida (m) | Vuelta (m) | Pasos por sentido |
|---|---:|---:|---:|
| Vila a la parada exterior de Escolapis | 110,338 | 110,338 | 2.455 |
| Escolapis a Rambla Principal por Col·legi | 126,100 | 126,100 | 2.809 |
| Vila a la Plaça de les Neus | 333,632 | 333,632 | 7.424 |
| Les Neus a la parada ante Sant Antoni Abat | 9,170 | 9,170 | 205 |

El recorrido llega a 0,528 y 0,625 m de los dos nodos de acceso de Diana. Evita el interior de la galería restringida 699239568-01 a -03. La parada ante la iglesia queda 0,460 m antes del extremo de 609995121-01. Los enlaces de prueba con la Vila se calcularon sobre la rejilla del paseo. Las líneas permanecen dentro del polígono B01 y solo coinciden con ejes restringidos en los dos cruces de Diana. Esto no acredita autorización de paso, pendientes ni anchura en la calle.

## Repetición y límites

Desde la raíz en Windows, ejecutar `python trabajo/revision_escritorio_b01.py`. Se necesitan Blender 5.3, Python con pywin32 y psutil, las bibliotecas de geodatos del proyecto y las pruebas locales `tramos-b01.json`, `neus-b01.json` y `diana-b01.json` en `explora/pruebas/`.

El [script](../trabajo/revision_escritorio_b01.py) abre el CMD original en un escritorio aislado. Comprueba el proceso hijo, el operador activo, el controlador interno y la rejilla. Envía al método modal los giros y W simulados. Llama a `move` en lotes de hasta 48 avances de 4,5 cm a 1,8 m/s de tiempo simulado. No asigna posiciones ni orientaciones al jugador. Comprueba cada avance con tolerancia de 10⁻¹⁰ m y cada vértice con 10⁻⁸ m. La instancia se cerró con código 0. Coincidieron las huellas SHA-256 y fechas de la escena, el CMD, los dos scripts del paseo y la rejilla.

Las nueve capturas, los vértices y los registros quedaron en local en `explora/pruebas/lanzadores/revision-cmd-b01/20261231-095017-856431/`. La ventana medía 3.440 × 1.366 píxeles en una GeForce RTX 4070. El cuadro de bienvenida del perfil temporal oculta parte de la vista. En la llegada a Sant Antoni Abat se ve al personaje frente a una pared lisa. Quedan pendientes el teclado físico, la revisión visual completa y los 352 ejes parciales o exteriores al recorte central. La ejecución acelerada no sirve para medir [fluidez](Fluidez-B01.md).
