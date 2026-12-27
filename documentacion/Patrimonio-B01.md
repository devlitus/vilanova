# Centrevila · Direcciones del catálogo histórico

27 de diciembre de 2026. Se cotejó una selección de **59 fichas arquitectónicas** del [Pla especial i catàleg del patrimoni històric-artístic i natural de Vilanova i la Geltrú](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf) con las direcciones del atlas. La copia escaneada muestra los códigos A-1 a A-137. Esta selección usa las vías y portales legibles susceptibles de corresponder a B01. Se debe consultar también el catálogo municipal vigente, revisar los cambios de numeración y localizar los inmuebles sin portal. La fecha es la del cotejo.

El [script de contraste](../trabajo/patrimonio_b01.py) conserva los sufijos y busca los extremos de cada intervalo por separado. De 75 consultas de portal, 49 tienen una coincidencia en B01, ocho solo fuera del barrio y 18 carecen de coincidencia exacta. Los candidatos de B01 corresponden a **46 fichas y 48 fincas distintas**. Los resultados detallados se guardan en la copia local en `explora/pruebas/patrimonio-b01.csv`.

- Las fichas A-19 y A-74 coinciden en el número 1 de la Plaça de les Cols. Resolver la identidad de cada inmueble antes de atribuir una fachada.
- A-51, en Vila 12, coincide con la excepción sin frente modular de Casa Olivella. Verificar la pieza singular y su entrada.
- A-68 y A-78 ofrecen candidatos con dos y seis frentes respectivamente. El número de frentes no demuestra fidelidad de la fachada ni accesibilidad.
- No se asignó automáticamente finca de B01 a las fichas A-31, 42, 55, 58, 62, 64, 66, 67, 71, 76, 77, 90 y 91. No interpretar un fallo de coincidencia como ausencia de edificio.

La revisión patrimonial queda abierta. Además de resolver los casos anteriores, se necesitan vistas fechadas para verificar a pie silueta, huecos, materiales y acceso de cada exterior.

## A-68 · Identificación de la Casa de la Vila

El [índice histórico, página 5](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf#page=5) y la [ficha de Pobles de Catalunya con fotografía de 2006](https://www.poblesdecatalunya.cat/element.php?e=777) sitúan la Casa de la Vila en el número 7. El [directorio del Ayuntamiento](https://www.vilanova.cat/directori/detall?id=9086) indica el 8. El atlas local tiene el 7 y carece del 8. Se conservan las dos numeraciones con su fuente para evitar atribuir la puerta de atención al punto catastral. Consulta del 27 de diciembre de 2026.

El [contraste en planta](../trabajo/ayuntamiento_b01.py) identifica el cuerpo municipal de la escena con la finca del 7. De los 473,17 m² proyectados del cuerpo, 472,68 m² coinciden con esa finca, el 99,90 % del cuerpo y el 99,71 % de la huella catastral. Se compararon las proyecciones de los triángulos de origen con las 953 huellas de B01 en coordenadas locales. El cálculo usa EPSG 25831, la matriz inversa del atlas y una rejilla de 1 mm al unir los triángulos. La precisión de cálculo no indica exactitud topográfica.

La pieza «Ajuntament · fachada y reloj» se trata aparte. Solo 0,30 m² de sus 70,57 m² proyectados coinciden con la finca. Los dos módulos genéricos miran hacia el lado opuesto a la plaza. La captura 40 del [primer ensayo](Accesos-B01.md#vistas-a-pie-de-calle) apuntaba hacia un módulo desde el otro lado del edificio. Esa oclusión no demuestra que falte la fachada principal.

Desde la posición inicial de la Vila (−3, 9), en primera persona, se ven los arcos de la planta baja, el cuerpo central destacado, el balcón corrido y el reloj. El pórtico y la organización del volumen central concuerdan con la descripción histórica. Quedan por cotejar el detalle ornamental, la posición de las puertas y la continuidad bajo los arcos. No se modificaron las piezas ni las direcciones.
