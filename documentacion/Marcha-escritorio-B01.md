# Centrevila · Marcha por tramo en el paseo de escritorio

**29 de diciembre de 2026 · Blender 5.3.1, compilación 6dba84d904e6.** De los 702 tramos de B01, **346 admiten ida y vuelta sin colisiones** en el controlador de la escena central. Hay 334 pasos directos y 12 desvíos con los mismos extremos. Otros cuatro ejes tienen al menos un extremo ocupado. Los 352 restantes exceden el recorte de 500 × 500 m.

El ensayo se ejecutó en segundo plano con el texto interno de `Vilanova - Paseo.blend`. La [prueba de apertura de Pasear.cmd](Inicio-CMD-B01.md) cubrió el inicio, el mapa y una marcha corta. Sigue pendiente recorrer el barrio completo desde el lanzador y probar el teclado físico. La [simulación de Explora](Marcha-B01.md) corresponde a otro controlador y otra rejilla.

## Resultados por lote

| Lote | Inventario | Directo | Desvío | Extremo ocupado | Parcial | Fuera |
|---|---:|---:|---:|---:|---:|---:|
| T1810 | 27 | 0 | 0 | 0 | 0 | 27 |
| T1909 | 27 | 3 | 0 | 0 | 0 | 24 |
| T1910 | 153 | 11 | 0 | 0 | 8 | 134 |
| T1911 | 15 | 0 | 0 | 0 | 0 | 15 |
| T1912 | 1 | 0 | 0 | 0 | 0 | 1 |
| T2008 | 4 | 0 | 0 | 0 | 0 | 4 |
| T2009 | 50 | 36 | 1 | 3 | 2 | 8 |
| T2010 | 163 | 158 | 5 | 0 | 0 | 0 |
| T2011 | 137 | 30 | 0 | 1 | 5 | 101 |
| T2012 | 16 | 0 | 0 | 0 | 0 | 16 |
| T2109 | 50 | 49 | 0 | 0 | 1 | 0 |
| T2110 | 51 | 45 | 6 | 0 | 0 | 0 |
| T2111 | 8 | 2 | 0 | 0 | 0 | 6 |
| **Total** | **702** | **334** | **12** | **4** | **16** | **336** |

De los 346 tramos completos, **206 son peatonales**, 118 tienen acceso estimado y 22 figuran como restringidos en el [inventario viario](Red-B01.md). El paso físico en la simulación no acredita permiso de acceso. Los 692 recorridos admitidos sumaron 311.244 pasos y 13.919,40 m sin colisiones. Cada sentido empieza en su extremo, sin probar la continuidad entre distintos tramos.

## Incidencias y desvíos

- **T2011 · 609995121-01.** Paso peatonal sin nombre de 1,882 m cerca de les Neus. La ida se detuvo a 27,1 cm del final tras seis pasos con colisión. La vuelta no pudo empezar en X −185,242953 e Y 215,366713. La [prueba de les Neus](Neus-B01.md) sitúa ese punto en la fachada y verifica una parada exterior a 46 cm.
- **T2009 · Bulevar Diana, 699239568-01, -02 y -03.** Los tres figuran como restringidos. El tramo central tiene ocupados ambos extremos y cada tramo lateral tiene ocupado el extremo que toca la galería. El [rodeo de Explora](Diana-B01.md) se evalúa por separado.

Los 12 desvíos siguientes pasaron en ambos sentidos. «Desliza» significa que se llegó por el eje con algún paso acortado. La longitud corresponde a una ida por el desvío.

| Lote | Eje | Vía | Ida y vuelta por el eje | Desvío (m) |
|---|---|---|---|---:|
| T2009 | 692619589-02 | Vapor | Desliza en ambas | 36,258 |
| T2010 | 692619584-01 | Miguel de Cervantes | Desliza en ambas | 25,700 |
| T2010 | 692619585-02 | Recreo | Bloqueo en ambas | 75,185 |
| T2010 | 699193808-01 | Plaça de la Vila | Bloqueo en ambas | 87,590 |
| T2010 | 699193810-01 | Plaça de la Vila | Bloqueo en ambas | 85,217 |
| T2010 | 704378459-01 | Santa Eulàlia | Desliza en ambas | 20,638 |
| T2110 | 704378459-01 | Santa Eulàlia | Desliza en ambas | 65,913 |
| T2110 | 704404977-01 | Sant Felip Neri | Desliza en ambas | 93,129 |
| T2110 | 704404980-02 | Col·legi | Desliza en ida y bloqueo en vuelta | 68,180 |
| T2110 | 704404983-02 | Col·legi | Bloqueo en ambas | 69,376 |
| T2110 | 704406548-01 | Sant Felip Neri | Desliza en ambas | 29,889 |
| T2110 | 804685549-01 | Santa Eulàlia | Desliza en ambas | 61,824 |

## Método y repetición

Desde la raíz, con la escena, los datos locales del atlas y el [inventario de tramos](../trabajo/tramos_b01.py) derivado de [OpenStreetMap](https://www.openstreetmap.org/copyright), ejecutar en PowerShell los dos comandos siguientes.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup -Y 'Vilanova - Paseo.blend' --python-exit-code 1 -P trabajo/marcha_escritorio_b01.py
python trabajo/marcha_escritorio_b01.py
```

1. El [script](../trabajo/marcha_escritorio_b01.py) coteja el texto interno `Pasear.py` con `trabajo/paseo.py` y la rejilla descomprimida con `trabajo/walk.bin`. La huella coincide con el [control de la escena](Escritorio-B01.md). Ejecuta `Paseo.move` y `free` originales con W simulada, orientación automática, avance de 1,8 m/s e intervalos de hasta 25 ms. Cada paso de hasta 4,5 cm se divide en cuatro. Las salidas de animación, cámara y vista se dirigen a objetos de prueba en memoria. No se guarda la escena.
2. De los 350 ejes interiores de la [tabla de cobertura](Cobertura-B01.md), todos caben en el límite estricto de 248 m por coordenada. Sobre 700 intentos hubo 668 recorridos directos, 15 con deslizamiento, 12 bloqueos y cinco orígenes ocupados. De 294.210 pasos, 1.059 se acortaron más de 10⁻¹⁰ m. Se exige llegar a cada vértice con error máximo de 10⁻⁸ m. Los ejes parciales y exteriores quedan excluidos del balance de marcha completa.
3. Si ambos extremos están libres, se buscan nodos interiores de B01 en una rejilla ortogonal de 25 cm a un máximo de 4 m del eje. Solo en 699193810-01 se necesitó ampliar a 6 m. Los enlaces a cada extremo miden como máximo 51 cm. Se recorren las alternativas con el mismo controlador. Quedan en local `explora/pruebas/marcha-escritorio-b01.csv` con 1.404 registros de eje y 24 de desvío, y `explora/pruebas/desvios-escritorio-b01.json` con los vértices.
4. El segundo comando usa las bibliotecas locales de geodatos para comprobar los identificadores, las dos direcciones y el recorte. Verifica que los desvíos conservan los extremos, no cruzan los 34 ejes restringidos y quedan en la unión de los 13 lotes con 0,000001 m de tolerancia por el redondeo de coordenadas. Las 1.229.568 celdas libres del mapa central están conectadas ortogonalmente con la Vila. Esa conexión puede salir de B01.

El controlador central desplaza al jugador en planta y aplica una oscilación al avatar. Esta prueba no mide rasantes, anchuras libres, suelo visible ni fachadas. No se han integrado plazas ni modificado las rutas de entrega.
