# Centrevila · Fluidez del paseo central en Blender

El 27 de diciembre de 2026 se midieron **31,25 redibujados por segundo** de media durante el avance simulado en las seis plazas. De los 463 intervalos medidos, cuatro superaron los 50 ms. La mediana fue de 30,65 ms, el percentil 95 de 41,64 ms y el máximo de 71,09 ms.

| Plaza | Avance acumulado (m) | Redibujados | Media por segundo | Percentil 95 (ms) |
| --- | ---: | ---: | ---: | ---: |
| Vila | 4,49 | 70 | 28,11 | 45,34 |
| Cotxes | 4,48 | 77 | 30,82 | 38,97 |
| Miró de Montgròs | 4,56 | 81 | 32,06 | 39,93 |
| Neus | 2,62 | 74 | 29,84 | 41,83 |
| Cols | 3,87 | 81 | 32,37 | 37,34 |
| Soler i Gustems | 4,51 | 86 | 34,24 | 34,14 |

## Condiciones y método

Se usaron el ejecutable, la escena `Vilanova - Paseo.blend`, el controlador `trabajo/iniciar.py` y las opciones `--factory-startup -Y` de [Pasear.cmd](../Pasear.cmd). Se inició directamente Blender 5.3.1 con `--no-window-focus --window-geometry 10 10 1280 800` y una sonda temporal en memoria. La vista 3D efectiva fue de 1.048 × 751 píxeles con Vulkan y una GeForce RTX 4070. La instancia usó un directorio de prueba local y se cerró con código 0. La fecha de modificación de la escena no cambió.

Tras dos segundos de calentamiento se activaron en orden los seis destinos con `jump` y se mantuvo W en el estado del controlador durante 2,5 s por destino. Se sumó la distancia horizontal entre actualizaciones de `move`, sin contar los saltos. En Neus y Cols se avanzó menos que en las demás plazas. Esta prueba no determina la causa ni valida la continuidad de la ruta.

Se registró el reloj de alta resolución al terminar cada dibujo de la interfaz del paseo en la vista activa. Se contaron 469 dibujos y se excluyeron los intervalos entre destinos. La media conjunta divide 463 intervalos entre 14,817 s. La medida refleja la frecuencia de dibujo de Blender en una ventana sin foco. Quedan fuera de esta prueba los fotogramas efectivamente presentados por el monitor, la interacción manual desde el CMD, las [variantes marítimas](Escritorio-B01.md) y el recorrido completo de B01.
