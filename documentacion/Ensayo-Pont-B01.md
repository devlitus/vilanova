# Pont del Nin · Ensayo independiente de Blender

**1 de enero de 2027 · B01-T2011 · Medidas estimadas.** Abre [Pasear Pont B01.cmd](<../Pasear Pont B01.cmd>) y avanza con **W** desde el carrer de Sant Antoni. **Inicio** devuelve al Pont, **Esc** sale del modo de paseo. Los demás controles y requisitos son los del [paseo de B01](Paseo-B01.md). Cierra la ventana de Blender para descartar el ensayo. El paseo estándar y la web conservan su geometría y sus colisiones originales.

![Bocas desde Sant Antoni y Plaça Llarga arriba, vistas interiores hacia el este y el oeste abajo](Ensayo-Pont-B01.jpg)

La banda gris visible al fondo desde Sant Antoni marca el límite del barrio, a pocos metros de la boca este. El ensayo conserva ese límite y las fachadas vecinas. No se han integrado plazas.

## Qué se ha modelado

El [generador del portal](../trabajo/modelo_pont_b01.py) toma las esquinas de la parte 3 de la finca 3349309CF9634N y conserva la cota superior local de 12,863 m. El [estudio de Catastro y OSM](Sant-Antoni-B01.md) sitúa 3,697 m del eje bajo la huella. Las [cinco fotografías de 2006 y 2017 y la descripción histórica](Referencias-Pont-B01.md) orientan los dos perfiles, la bóveda rebajada, las jambas, las 15 dovelas del medio punto, la ventana y el pretil.

| Hipótesis del modelo | Luz | Arranque | Clave |
|---|---:|---:|---:|
| Sant Antoni, oeste, arco rebajado y bóveda | 3,38 m | 2,86 m | 3,53 m |
| Plaça Llarga, este, medio punto | 2,78 m | 1,90 m | 3,29 m |

Las alturas parten de Z local 3,86 m. El terreno mantiene su pendiente. El metro de espesor del portal oriental aproxima la descripción histórica. Se estiman el centrado, las cotas, la modulación de piedra, los colores y los detalles superiores. Faltan las mediciones de campo de ambos vanos y del pavimento. La torre, la mampostería vecina y la iluminación quedan fuera del ensayo.

## Comprobación

El [lanzador de ensayo](../trabajo/ensayo_pont_b01.py) reutiliza la preparación y el operador de B01. En los datos temporales sustituye diez triángulos y dos módulos de fachada por 2.502 triángulos. Abre 139 celdas en una franja de dos metros inscrita en el vano menor. Queda margen entre el límite lateral del movimiento y la piedra. Esta hipótesis difiere de la antigua prueba de 52 celdas sin geometría.

En un escritorio aislado de Windows, Blender 5.3.1 recorrió **48,759 m por sentido**, con 978 pasos de hasta 5 cm por trayecto, mediante W simulada y giro automático. La variación máxima de cota fue de 2,38 mm por paso. Se comprobaron Inicio, Esc, cuatro vistas, 51 rayos longitudinales sin obstrucciones en tres alturas y seis bloqueos laterales con paredes visibles. Queda pendiente el control manual.

| Rejilla de Blender | Eje | Desvío | Perímetro | Pendiente |
|---|---:|---:|---:|---:|
| Original | 627 | 20 | 47 | 8 |
| Ensayo | 630 | 20 | 47 | 5 |

Solo cambiaron 151043682-02, 802728494-01 y 802728495-01 de T2011. Coincidieron los informes de los otros 699 tramos.

Para repetir el control, ejecuta `python -X utf8 trabajo/ensayo_pont_b01.py --probar`. La ejecución revisada dejó `control.json`, `regresion.json`, las cuatro capturas y la vista conjunta en `explora/pruebas/lanzadores/pont-b01-20270101-123837-471765/`.
