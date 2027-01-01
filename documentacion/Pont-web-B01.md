# Pont del Nin · Paso a pie en Explora

**1 de enero de 2027 · B01-T2011 · A-21.** En la copia web de prueba se puede cruzar el Pont del Nin en ambos sentidos. Desde Sant Antoni se ve primero el arco rebajado y después la abertura más estrecha. Desde el lado de la Plaça Llarga se ve el medio punto. El [rodeo exterior](Sant-Antoni-B01.md) sigue disponible.

![Bocas desde Sant Antoni y desde Plaça Llarga en la fila superior. Abajo, vistas desde el interior hacia el este y hacia el oeste.](Pont-web-B01.jpg)

El [generador web](../trabajo/pont_web_b01.py) reutiliza la geometría del [ensayo de Blender](Ensayo-Pont-B01.md). En la parte 3 de la finca `3349309CF9634N` sustituye diez triángulos por 2.502 y omite los dos frentes genéricos de las bocas al dibujarlas. Conserva los 2.074 registros de frentes de B01. Habilita 139 celdas de 25 cm dentro del vano y mantiene la pendiente.

Las [referencias de 2006 y 2017](Referencias-Pont-B01.md) permiten distinguir las dos formas y la bóveda. Las luces de 3,38 y 2,78 m, las cotas del arranque y la clave, los acabados y las juntas son estimaciones. Faltan medidas de campo. La intervención se limita al paso y al cuerpo que lo cubre.

## Prueba de marcha

En Chrome 159.0.8154.113 el recorrido de Sant Antoni midió **48,759 m por sentido**. La prueba de movimiento dio 978 pasos de hasta 5 cm por trayecto, sin colisiones y con un salto máximo de 2,38 mm. Los seis intentos transversales se detuvieron a 0,85 o 1,10 m del eje de ensayo. El recorrido con W simulada y giro automático completó cada sentido en 273 fotogramas.

La [comparación](../app/proyecto/pruebas/marcha-chrome-b01.mjs) con la marcha histórica detectó seis cambios entre 1.454 pruebas. Los ejes `151043682-02`, `802728494-01` y `802728495-01` de T2011 pasaron a directos en ambos sentidos. Coincidieron los otros 699 ejes y las 50 pruebas de alternativas. Los [circuitos](../app/proyecto/pruebas/circuitos-b01.mjs) recorrieron 666 tramos en ambos sentidos, repartidos entre 14 componentes, con 25.123,15 m en total y regreso exacto a cada origen. Quedaron fuera los tramos restringidos y los que carecen de conexión acreditada entre extremos.

## Repetición en una copia de prueba

Desde la raíz, con Python, NumPy, las dependencias de `app/proyecto` y Chrome instalados, ejecutar en PowerShell.

```powershell
python -X utf8 trabajo/pont_web_b01.py --compilar
$env:EXPLORA_JUEGO_B01 = 'explora/pruebas/pont-web-b01'
node app/proyecto/pruebas/marcha-chrome-b01.mjs --pont --circuitos
Remove-Item Env:EXPLORA_JUEGO_B01
```

En la copia, `pruebas/chrome-b01/` contiene las cuatro vistas y los controles `pont.json`, `comparacion.json`, `circuitos.json` y `recorridos.json` con las firmas de los tres archivos cargados. El ensayo aislado documentado precede a la combinación con la capilla y el menú patrimonial.
