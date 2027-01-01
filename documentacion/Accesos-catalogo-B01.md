# Centrevila · Cinco paradas exteriores del catálogo

**31 de diciembre de 2026.** Explora permite caminar desde P01, en la Plaça de la Vila (−3, 9), hasta las cinco paradas exteriores identificadas en el [catálogo revisado](Catalogo-revisado-B01.md) y volver a P01 sin recolocar al jugador. Node y Chrome completaron los **10 trayectos**, con **38.338 pasos** de hasta 5 cm, **1.914,03 m** acumulados y **0 colisiones**. El mayor cambio de cota en un paso fue de **2,49 mm**.

## Paradas y resultado

Se proyectó el punto público de cada ficha sobre el borde más próximo de su huella catastral. Se comprobó que la dirección exterior desde ese borde apunta hacia la vía indicada y se situó la parada a 1,50 m del punto de borde, fuera de las huellas de B01. Las coordenadas de la tabla son locales del atlas y están en metros. Las distancias de marcha son de ida. Los márgenes son mínimos a lo largo de toda la polilínea y valen en ambos sentidos.

| Ficha y frente de aproximación | Parada X, Y | Ida (m) | Eje restringido (m) | Bolardo (m) | Límite B01 (m) |
|---|---:|---:|---:|---:|---:|
| A-31 · Teatre Principal · Rambla Principal | −174,459 / 132,681 | 279,29 | 1,31 | 87,85 | 55,83 |
| A-62 · Capella de Sant Sebastià · Sant Sebastià | 44,558 / −42,138 | 92,22 | 68,00 | 236,65 | 72,66 |
| A-64 · Can Jenaro Ferrer i Vidal · Sant Joan | −24,955 / 164,320 | 176,25 | 68,58 | 147,70 | 81,02 |
| A-66 · Casa Escofet · Sant Gregori | −103,748 / 220,275 | 291,42 | 2,27 | 42,19 | 83,45 |
| A-76 · Casa Boix o Can Jaumet · Caputxins | −13,188 / 112,072 | 117,84 | 68,58 | 186,66 | 81,02 |

La búsqueda usa la capa viaria de 25 cm y admite celdas fuera de ella cerca de P01. El cómputo por pasos suma **8,69 m** terminados fuera de esa capa al contar ambos sentidos. El corte de las polilíneas en los bordes de celda da **8,67 m** y localiza todos esos intervalos junto a P01. Cada trayecto recorre 0,64 m fuera de la capa en A-31 y A-66, o 1,02 m en A-62, A-64 y A-76. Las cinco llegadas quedan sobre la capa viaria.

Shapely verificó que el perímetro del atlas contiene las cinco líneas completas, que sus longitudes coinciden con la marcha en ambos sentidos y que respetan un margen de 1 m a los 34 ejes restringidos y a los dos puntos con bolardo del [inventario de B01](Red-B01.md). Estos márgenes se miden respecto a ejes y puntos cartografiados. La comprobación de accesos reales requiere verificar umbrales, anchos y permisos de paso. En A-62 y A-64, las referencias públicas sitúan el inmueble y la posición del umbral sigue pendiente. La fidelidad visual de los cinco exteriores requiere su propia revisión.

Las cinco referencias son distintas de las 49 del [ensayo anterior](Accesos-B01.md#último-giro-de-can-font). En conjunto, ambos ensayos registran llegadas a **54 fincas candidatas** de la selección histórica de Centrevila. Cada ensayo conserva sus condiciones de prueba.

## Reproducción local

Con los datos locales de Explora y el atlas, preparar los [tramos y perfiles de marcha](Marcha-B01.md) y el [ensayo de las 49 fincas](Accesos-B01.md#revisión-del-foment). Ejecutar desde la raíz con Node.js, `playwright-core`, Chrome y el Python que usa `trabajo/tramos_b01.py`.

```powershell
node app/proyecto/pruebas/accesos-catalogo-b01.mjs
```

El [ensayo de marcha](../app/proyecto/pruebas/accesos-catalogo-b01.mjs) llama al [control geométrico](../trabajo/accesos_catalogo_b01.py) para calcular las paradas y verificar las líneas. Guarda paradas, vértices, márgenes y métricas de los dos sentidos en `explora/pruebas/accesos-catalogo-b01.json`. Se verificó con Node 26.15.1, Python 3.12.10 y Chrome 159.0.8154.113. Chrome ejecutó el controlador compilado de Explora mediante una sonda en memoria, sin pulsaciones manuales de teclado. El SHA-256 de `explora/juego.js` antes de la instrumentación fue `897e75de9c219fbcb5af60c47afa77e936d30633b166323656bcebfa83080a23`.
