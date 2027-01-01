# Sant Sebastià 7B · Fachada de la capilla en Explora

**1 de enero de 2027 · A-62 · Finca 3345331CF9634N.** En la prueba web el frente de vivienda con balcones deja paso a una portada de medio punto, un óculo y una espadaña de una sola abertura. La parada sigue en la calle. La puerta está cerrada.

![Fila superior con el frente de vivienda anterior. Fila inferior con la portada, el remate de la capilla y la vista oblicua desde los mismos tres encuadres.](Capilla-web-B01.jpg)

## Referencia y estimaciones

La [revisión del catálogo](Vistas-catalogo-B01.md#sant-sebastià-7b) distingue el 7 bis del 7 residencial. Las [fotografías y la descripción publicadas por Joan Dalmau Juscafresa el 16 de septiembre de 2026](https://joandalmaujuscafresa.blogspot.com/2026/09/capella-de-sant-sebastia-vilanova-i-la.html) muestran el cambio de color del muro a la altura de la portada, los cables que suben sobre el arco, el marco circular del óculo y la pequeña abertura bajo la cumbrera. Desde cerca el alero oculta parte de la espadaña.

El [modelo web](../trabajo/capilla_web_b01.py) sitúa la puerta en el centro de los 8,73 m de fachada del atlas. Se estiman la luz de 1,78 m, la cota del centro del óculo a 7,30 m y el remate a 13,60 m sobre el suelo. El color, la carpintería, la campana y los herrajes son aproximaciones. Quedan por medir el umbral y las alturas. Se conserva el resto del edificio y se limita el cambio al exterior visto desde Sant Sebastià.

## Comprobación en Chrome

En la malla `Sector_1_-1` del paquete `centro` se sustituyen 978 triángulos por 3.228. El generador comprueba la firma de la malla de partida y conserva las demás partes del paquete, incluida la rejilla que recibe. En Chrome 159.0.8154.113 la marcha de la Vila a la parada y de vuelta recorrió **184,435 m en 3.692 pasos** tanto antes como después. No hubo bloqueos y la posición final fue (−3, 9).

La [prueba de vistas](../trabajo/probar_capilla_web_b01.mjs) usa el mismo código del juego para ambas tomas. En la primera sirve la base histórica y en la segunda la base web de la copia combinada. La entrada y el remate se observan a 4,30 m de la fachada. Para la vista oblicua se desplaza la cámara 4,10 m hacia un lateral, a 3,65 m del plano de fachada. El indicador de calle y el minimapa se actualizan en las tres posiciones.

En un [ensayo independiente del menú de Patrimonio](../app/proyecto/pruebas/paseos-patrimonio-b01.mjs), la ruta A-62 recorrió 92,22 m desde la Vila. La imagen de llegada muestra la puerta y el arco en tercera persona, el rótulo «Carrer de Sant Sebastià» y el aviso «Parada exterior · Capella de Sant Sebastià».

Para repetir la comparación con la copia combinada ya preparada, desde la raíz en PowerShell.

```powershell
$env:EXPLORA_JUEGO_B01 = 'explora/pruebas/patrimonio-web-b01/candidata'
node trabajo/probar_capilla_web_b01.mjs
Remove-Item Env:EXPLORA_JUEGO_B01
```

En `explora/pruebas/capilla-web-b01/combinada/` quedan seis capturas, la lámina y `control.json` con las coordenadas, las firmas y los resultados de marcha. Para aislar la intervención en la capilla, ejecutar primero `python -X utf8 trabajo/capilla_web_b01.py` y después la misma prueba de Node sin la variable de entorno. Las pruebas no modifican las escenas de Blender.
