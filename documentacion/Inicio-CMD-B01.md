# B01 · Inicio del paseo central desde Windows

El 27 de diciembre de 2026, [Pasear.cmd](../Pasear.cmd) abrió la Plaça de la Vila en una ventana de Blender 5.3.1 de 3.440 × 1.366 píxeles. El operador de paseo `VIEW3D_OT_vilanova` estaba activo. Se comprobó el mapa y una ida y vuelta corta con eventos simulados en el controlador. **La respuesta al teclado físico sigue pendiente.**

## Condiciones del ensayo

Se ejecutó `cmd.exe /d /c Pasear.cmd` desde la raíz en un escritorio aislado de Windows. Se identificó la ventana por el proceso hijo de ese CMD, el ejecutable y la escena. El lanzador conservó sus argumentos originales, incluidos `--factory-startup -Y`, `Vilanova - Paseo.blend` y `-P trabajo\iniciar.py`. Una sonda de prueba cargada mediante `BLENDER_SYSTEM_SCRIPTS` registró la posición de `Paseante` y obtuvo capturas de la ventana con `bpy.ops.screen.screenshot`.

El perfil temporal vacío hizo que apareciera el cuadro de configuración inicial de Blender sobre parte de la vista. En el escritorio inactivo, los mensajes de tecla enviados solo a esa ventana no cambiaron el mapa ni la posición. Esta prueba no permite atribuir la causa al lanzador ni al controlador.

## Respuesta del controlador

En una segunda ejecución se enviaron eventos de pulsación y liberación al método `modal` del operador activo. El temporizador del paseo actualizó la marcha. La sonda no asignó posiciones al personaje ni llamó a `move` o `jump`.

| Acción | X (m) | Y (m) | Resultado |
| --- | ---: | ---: | --- |
| Inicio | −3,000 | 9,000 | Plaça de la Vila y controles visibles |
| M | −3,000 | 9,000 | Plano ampliado y lista de las seis plazas |
| M y avance con W | −2,689 | 5,559 | Mapa reducido y avance de 3,46 m |
| Retroceso con S | −3,003 | 9,034 | Retroceso de 3,49 m, a 3,44 cm del inicio |

Las distancias son desplazamientos horizontales entre posiciones. Las cuatro capturas y sus registros quedaron en local en `explora/pruebas/lanzadores/cmd-b01/205410/`. Blender cerró la instancia de prueba con código 0 y sin cambios pendientes. Los hashes SHA-256 y las fechas de modificación del CMD, la escena y el script de inicio coincidieron antes y después.

Para completar la comprobación manual, despejar la pantalla de bienvenida si aparece, situar el puntero sobre la vista 3D y comprobar M, W, S y Esc según la guía local `Paseo-Blender.txt`. El ensayo se limita al inicio del [recorte central](Cobertura-B01.md). La [medición de fluidez](Fluidez-B01.md) y el recorrido de los 13 lotes son comprobaciones independientes.
