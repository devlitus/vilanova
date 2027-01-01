# Centrevila · Cinco fachadas a pie de calle

**1 de enero de 2027.** En [Pasear B01.cmd](<../Pasear B01.cmd>) se completaron las cinco [rutas del catálogo](Accesos-catalogo-B01.md) desde la Vila y sus regresos. En todas las paradas se ve una superficie de fachada. **La capilla de Sant Sebastià aparece como vivienda con balcones.** Queda pendiente comprobar y corregir su representación en la web. Las imágenes corresponden al paseo de Blender.

![De izquierda a derecha, frente a la altura de los ojos, vista hacia arriba y vista oblicua para las cinco fincas](Vistas-catalogo-B01.jpg)

La primera vista se tomó a 1,50 m de la huella catastral, con la cámara a 1,63 m sobre el terreno. Las dos siguientes se tomaron un metro más atrás. La distancia de la tabla mide el primer impacto del rayo horizontal central en la escena. La posición de los elementos decorativos puede adelantar el impacto respecto de la huella.

| Ficha | Malla y distancia | Lectura de las capturas |
|---|---|---|
| A-31 · Teatre Principal | `F03-0` · 1,379 m | Arcos, vidrio y balcones del módulo genérico. Falta identificar el teatro por su fachada. |
| A-62 · Sant Sebastià 7B | `Centro` · 1,414 m | Huecos rectangulares y balcones. No se distingue la portada de la capilla. |
| A-64 · Can Jenaro Ferrer i Vidal | `F03-4` · 1,281 m | Puerta de dos hojas bajo arco y balcones. La posición del umbral real sigue pendiente. |
| A-66 · Casa Escofet | `botiga` · 1,338 m | Escaparate verde y alzado rojizo. El comercio es una representación genérica. |
| A-76 · Casa Boix | `botiga` · 1,333 m | Se repite el escaparate. No se aprecian los esgrafiados de la [referencia de 2006](https://www.poblesdecatalunya.cat/element.php?e=813). |

## Sant Sebastià 7B

El [plan especial, ficha A-62](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=5) identifica el 7 bis. El [cruce con Catastro](Catalogo-revisado-B01.md) lo sitúa en la finca `3345331CF9634N`, contigua al 7 residencial. Las [fotos y descripción del inventario municipal publicadas por Joan Dalmau Juscafresa el 16 de septiembre de 2026](https://joandalmaujuscafresa.blogspot.com/2026/09/capella-de-sant-sebastia-vilanova-i-la.html) sitúan la única fachada a calle en Sant Sebastià, con puerta central de medio punto, óculo y espadaña de un arco. También se pueden consultar las [dos fotografías de Commons](https://commons.wikimedia.org/wiki/Category:Sant_Sebasti%C3%A0_de_Vilanova_i_la_Geltr%C3%BA).

En coordenadas locales del atlas, la arista de la huella hacia esa calle une (47,271, −44,955) y (44,091, −36,829). La parada mira al punto (45,955, −41,592) de esa arista. La referencia pública sitúa el inmueble, sin fijar el umbral exacto.

En `app/proyecto/geodatos/origen.json` existe el objeto **Església Ortodoxa de Sant Sebastià** del grupo 02. La fila correspondiente en `app/proyecto/geodatos/contraste.csv` lo vincula al cuerpo `3345331CF9634N_part2`. La revisión de `fachadas/Revision.csv` conserva la pieza y registra cero tramos modulares. En las tres tomas el rayo central intercepta la malla agrupada `Centro`. La presencia del volumen y su nombre no acreditan el detalle de la iglesia. Para la revisión web conviene contrastar esa pieza con las fotografías antes de añadir otro frente. Se conservaron los modelos y las colisiones.

## Reproducir la prueba

Con los [requisitos del paseo](Paseo-B01.md) y `explora/pruebas/accesos-catalogo-b01.json` generado mediante el [ensayo de accesos](Accesos-catalogo-B01.md#reproducción-local), ejecutar desde la raíz en Windows.

```powershell
python trabajo/preparar_paseo_b01.py --catalogo
```

El [control](../trabajo/vistas_catalogo_b01.py) abre el CMD en un escritorio aislado. Simula el avance del operador, verifica posiciones, longitudes y altura de cámara y registra el primer impacto de cada toma. Los trayectos suman 1.914,03 m y los movimientos para encuadrar añaden 10 m. El ensayo se hizo con Blender 5.3.1 y una GeForce RTX 4070. Cada ejecución deja las 15 capturas del visor, `control.json` y `catalogo.jpg` en la carpeta indicada en consola bajo `explora/pruebas/lanzadores/`. La inspección visual de esas imágenes es independiente del control de movimiento.
