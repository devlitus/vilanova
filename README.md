# Vilanova i la Geltrú a pie

Juego de exploración en Blender y Three.js. El paseo web disponible recorre 500 × 500 m del centro y conecta seis plazas. El objetivo es extender el paseo a todo el municipio.

## Preparar el paseo web

Desde la raíz del repositorio, con Node.js y npm (probado con Node.js 26), ejecuta lo siguiente.

```sh
cd app/proyecto
npm ci
npm run build
npm test
```

Abre el archivo generado `app/Vilanova.html` en el navegador. En Windows también puedes ejecutar `app/Iniciar web local.cmd`. La prueba adicional `npm run test:web` usa Chrome instalado en el equipo.

Consulta la [guía del juego](documentacion/Juego-web.md) y las [fuentes y atribuciones del modelo](documentacion/Fidelidad-web.md), incluidas las del ICGC, la Dirección General del Catastro y © OpenStreetMap contributors.

## Avance por barrios

Centrevila (B01) está implementado y pendiente de verificación completa. El siguiente barrio previsto es Nucli Antic (B02).

- [Plan de las 18 fases](documentacion/Plan-implementacion-por-barrios.md)
- [Verificación de Centrevila](documentacion/Verificacion-Centrevila.md)
- [Estado del juego](documentacion/Estado-del-juego.md)

El repositorio incluye los recursos para compilar la web, scripts de Blender, pruebas y documentación seleccionada. Los lanzadores de escritorio requieren las escenas originales locales. Los archivos Blender, el atlas de trabajo, las fuentes cartográficas originales y los respaldos quedan fuera de esta publicación. Algunos enlaces de las guías apuntan a esos archivos locales.
