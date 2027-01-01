# Vilanova i la Geltrú · Paseo por el centro

Abre [Vilanova.html](../app/Vilanova.html) con doble clic. El archivo incluye la aplicación Three.js, los modelos, el callejero y el mapa. Puedes copiarlo solo. Necesita un navegador moderno con WebGL 2 y aceleración gráfica. El paseo funciona sin internet. Solo los enlaces de las fuentes llevan a páginas externas.

La copia local de trabajo incluye además [Explorar.html](../explora/Explorar.html). Pulsa **B** para abrir los paseos de Centrevila. Se han probado los puntos de llegada de sus 13 lotes y seis plazas. Elige **Ruta a pie** en un lote para seguir la guía desde la Vila sin salir de Centrevila. [Guía corregida en los 13 destinos desde la Vila](Guia-interior-B01.md). Consulta el [acta de verificación](Verificacion-Centrevila.md) para conocer los límites del recorrido. Esta versión requiere la carpeta local `explora`, excluida del repositorio público.

En **B → Patrimonio** puedes salir desde la Vila hacia el Teatre Principal, la capilla de Sant Sebastià, Can Jenaro, Casa Escofet o Casa Boix. [Controles y distancias](Paseos-patrimonio-web-B01.md).

**Cobertura de Centrevila por versión.** De los 702 tramos del inventario, el recorte central contiene 350 completos, 16 parciales y deja 336 fuera. Explora tiene llegadas en los 13 lotes. La simulación en ambos sentidos completó 676 tramos por el eje y 21 por un desvío entre los mismos extremos. El [Pont del Nin](Pont-web-B01.md) ya se puede cruzar. Quedan cinco tramos sin conexión individual comprobada. En Cotxes se puede girar hacia Santa Eulàlia a unos pasos de la esquina. Para evitar el interior comercial de Diana, sigue el [rodeo de 126 m](Diana-B01.md). Consulta la [tabla por lote](Cobertura-B01.md) para distinguir la cobertura geométrica del paso comprobado.

Empiezas delante del Ayuntamiento, en la Plaça de la Vila. Abre **Mapa y destinos** y elige una de las seis plazas. **Ruta a pie** gira la cámara hacia el primer tramo y dibuja círculos dorados. Al desviarte, la ruta se vuelve a calcular. **Ir ahora** te lleva al destino. Las distancias pertenecen al modelo virtual.

| Control | Acción |
| --- | --- |
| W, A, S, D | Avanzar, izquierda, retroceder y derecha en relación con la cámara |
| Mayús | Correr |
| Arrastrar o usar las flechas | Girar e inclinar la cámara |
| V | Alternar primera y tercera persona |
| M | Mapa, plazas visitadas, distancia y desnivel neto aproximado |
| 1 a 6 | Viajar a una plaza. Con el mapa abierto seleccionan el destino |
| I | Leer la ficha de la plaza en la que estás |
| L | Alternar luz de día y atardecer |
| F | Pantalla completa si el navegador lo permite |
| H | Ayuda y créditos |
| Esc | Cerrar el panel o cancelar la ruta |

En una pantalla táctil, arrastra la palanca para caminar y llévala al extremo para correr. Arrastra en la escena para mirar.

## Alcance

La visita cubre un cuadrado de **500 × 500 m** del centro. La Plaça de la Vila es la zona más detallada. Los edificios de otras calles combinan volúmenes del modelo, estimaciones de altura y fachadas genéricas. La geometría de los monumentos es esquemática. Las notas históricas describen los lugares reales. No hay interiores ni simulación de tráfico. Las visitas se cuentan mientras la página permanece abierta.

* [Fuentes, fecha de las imágenes y validación](Fidelidad-web.md)
* [Vista inicial](../app/proyecto/pruebas/capturas/vista.jpg)
* [Mapa de destinos](../app/proyecto/pruebas/capturas/mapa.jpg)
* [Ejemplo de itinerario](../app/proyecto/pruebas/capturas/ruta.jpg)

El archivo de Blender y su lanzador se mantienen en la raíz del proyecto. La aplicación tiene su propia iluminación, relieve, mobiliario y controles. Los cambios en Blender requieren volver a exportar el proyecto para verlos en la web.

