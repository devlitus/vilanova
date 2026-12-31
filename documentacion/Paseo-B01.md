# Paseo de prueba por Centrevila en Blender

Abre [Pasear B01.cmd](<../Pasear B01.cmd>) en Windows. El paseo comienza en la Plaça de la Vila, en primera persona. Puedes recorrer los 13 lotes de Centrevila. La franja gris con una banda de color marca el límite del barrio en la maqueta.

![Mapa de Centrevila y vistas de Mercè, Bomba y Sant Pau en Blender](Paseo-B01.jpg)

| Control | Acción |
| --- | --- |
| W, A, S, D | Avanzar, moverse a la izquierda, retroceder y moverse a la derecha |
| Mayús al caminar | Correr |
| Flechas o arrastre con el botón derecho | Girar y mirar hacia arriba o abajo |
| M | Mostrar u ocultar el mapa, con el norte arriba y la posición en verde |
| Av Pág y Re Pág | Saltar al destino siguiente o anterior |
| Inicio | Regresar a la Vila |
| Esc | Terminar el paseo y devolver el control a Blender. Después puedes cerrar la ventana |

El rótulo identifica el destino de referencia más cercano. Los saltos mantienen las coordenadas de Explora. En T1909, T1911, T1912, T2008 y T2111 la cámara se orienta hacia el interior. Si cambias de ventana, se sueltan las teclas y se cancela el arrastre.

## Alcance del modelo

Este lanzador genera una escena temporal a partir del [anillo del atlas](Red-B01.md#diferencias-de-perímetro), el terreno, la rejilla y los modelos locales de Explora. El [paseo central](Paseo-Blender.txt) sigue usando su escena y sus controles. El lanzador de B01 no abre archivos de trabajo de Blender ni incorpora los estudios de plazas.

Las alturas, los colores y las fachadas son interpretaciones del modelo. El pavimento se subdivide en zonas de cambio de material y se suaviza el color entre vértices. Los detalles de fachada, comercio y mobiliario se cargan cerca del jugador. Persisten volúmenes sin detalle, especialmente en T1911 y T2012. Al mirar hacia el borde pueden verse cortes en edificios y el cierre de la maqueta. El cierre es una referencia visual, sin correspondencia con una pared real. Las colisiones proceden de la rejilla de Explora y del límite del atlas. No se recalculan a partir de las caras visibles.

## Prueba del 31 de diciembre de 2026

Se abrió el CMD en un escritorio aislado de Windows con Blender 5.3.1 y una GeForce RTX 4070. En la Vila, W desplazó al jugador 5,402 m en tres segundos. En cada uno de los 13 destinos avanzó 0,90 m. Se revisaron las capturas del inicio, el mapa, la marcha y los 13 lotes. Se probaron WASD, Mayús, las flechas, M, ambos cambios de lote, Inicio, la pérdida de foco con movimiento y arrastre activos y la salida con Esc. Las entradas se simularon en el operador de Blender. Queda por probar el teclado y el ratón físicos.

Durante la marcha en la Vila se midieron 506 intervalos entre llamadas a `SpaceView3D.POST_PIXEL` en un área de 2823 × 1219 píxeles. En 2996,972 ms de observación, la mediana fue de 6,503 ms, el percentil 95 de 7,214 ms y el máximo de 25,864 ms. El temporizador de movimiento se solicita cada 25 ms y varios redibujados pueden mostrar la misma posición. La muestra mide la actividad de dibujo de Blender. Se desconoce cuántos fotogramas llegaron al monitor y el resultado en otros recorridos.

El ensayo de los **702 identificadores** se ejecutó en esa misma instancia con la función de movimiento del juego. Se probaron ambos sentidos por separado, con pasos de hasta 5 cm. Cada desvío parte de los extremos del eje original. Esta prueba evalúa los tramos individualmente. No acredita un recorrido continuo por todos ellos ni la apertura al público de las vías restringidas.

| Prueba | Eje | Desvío | Extremo fuera | Bloqueo | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Límite del juego y coordenadas originales | 627 | 20 | 47 | 8 | 702 |
| Solo los 47 afectados, con el extremo recortado dentro del límite | 46 | 1 | 0 | 0 | 47 |
| Diagnóstico independiente con margen exterior de 1 mm | 673 | 21 | 0 | 8 | 702 |

**647 recorridos** admitieron ida y vuelta entre los extremos originales en el límite exacto. Los otros **47 casos de perímetro** tienen un extremo a menos de 0,535 mm del anillo por diferencias entre recortes cartográficos. En copias de prueba se recortó cada línea en el límite y se avanzó 1 mm sobre ella hacia el interior. El mayor acortamiento fue de 38,745 mm por el ángulo de cruce. Las 47 variantes admitieron ida y vuelta. Santa Eulàlia (T2110, 804685549-01) necesitó el desvío. Los originales se conservaron. El margen exterior de diagnóstico nunca se utiliza para caminar.

El conjunto de 647 recorridos originales y 47 variantes interiores sumó 526.792 pasos en 26.293,674 m entre ida y vuelta. Los **ocho bloqueos** persistieron en el diagnóstico y coinciden con la [prueba de Explora](Marcha-B01.md#incidencias-para-revisar).

| Lugar | Acceso del inventario | Identificadores dentro del lote |
| --- | --- | --- |
| T2009 · Bulevar Diana | Restringido | 699239568-01, 699239568-02, 699239568-03 |
| T2010 · Cotxes y Santa Eulàlia | Peatonal | 704378458-01, 704378459-01 |
| T2011 · Sant Antoni | Estimado | 151043682-02, 802728494-01, 802728495-01 |

## Repetir la prueba

Se necesitan Blender 5.3 en su ubicación estándar de Windows, Python y Node.js en PATH, los datos locales de atlas y Explora, los módulos de la aplicación web y NumPy, Shapely y SciPy de `app/proyecto/geodatos/lib`. El ensayo aislado requiere además pywin32, Pillow y los inventarios `tramos-b01.json` y `alternativas-b01.json` en `explora/pruebas/`. Se utilizaron Python 3.12.10 y Node.js 26.15.1.

Desde la raíz del proyecto en PowerShell, ejecuta

```powershell
python trabajo/preparar_paseo_b01.py --probar
```

La consola indica la carpeta de la ejecución bajo `explora/pruebas/lanzadores/paseo-b01-*`. Allí quedan las 16 capturas, `previa.jpg`, el registro de consola y cuatro informes locales.

| Archivo | Contenido |
| --- | --- |
| `control.json` | Versión, dispositivo gráfico, posiciones, avance, intervalos de redibujado, desactivación de ventana, resúmenes y salida |
| `tramos.json` | Ensayo de los 702 identificadores con el límite exacto del juego |
| `recortes-1mm.json` | Extremos originales, intersecciones, coordenadas interiores y marcha de las 47 variantes |
| `diagnostico-1mm.json` | Ensayo separado de los 702 identificadores con margen de diagnóstico |
