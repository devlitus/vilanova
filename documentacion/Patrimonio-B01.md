# Centrevila · Direcciones del catálogo histórico

27 de diciembre de 2026. Se cotejó una selección de **59 fichas arquitectónicas** del [Pla especial i catàleg del patrimoni històric-artístic i natural de Vilanova i la Geltrú](https://www.espaiinternet.org/unescogarraf/attachments/109_pla_especial_edificis_catalogats_r.pdf) con las direcciones del atlas. La copia escaneada muestra los códigos A-1 a A-137. Esta selección usa las vías y portales legibles susceptibles de corresponder a B01. Se debe consultar también el catálogo municipal vigente, revisar los cambios de numeración y localizar los inmuebles sin portal. La fecha es la del cotejo.

El [script de contraste](../trabajo/patrimonio_b01.py) conserva los sufijos y busca los extremos de cada intervalo por separado. De 75 consultas de portal, 49 tienen una coincidencia en B01, ocho solo fuera del barrio y 18 carecen de coincidencia exacta. Los candidatos de B01 corresponden a **46 fichas y 48 fincas distintas**. Los resultados detallados se guardan en la copia local en `explora/pruebas/patrimonio-b01.csv`.

- Las fichas A-19 y A-74 coinciden en el número 1 de la Plaça de les Cols. Resolver la identidad de cada inmueble antes de atribuir una fachada.
- A-51, en Vila 12, coincide con la excepción sin frente modular de Casa Olivella. Verificar la pieza singular y su entrada.
- A-68 y A-78 ofrecen candidatos con dos y seis frentes respectivamente. El número de frentes no demuestra fidelidad de la fachada ni accesibilidad.
- No se asignó automáticamente finca de B01 a las fichas A-31, 42, 55, 58, 62, 64, 66, 67, 71, 76, 77, 90 y 91. No interpretar un fallo de coincidencia como ausencia de edificio.

La revisión patrimonial queda abierta. Además de resolver los casos anteriores, se necesitan vistas fechadas para verificar a pie silueta, huecos, materiales y acceso de cada exterior.
