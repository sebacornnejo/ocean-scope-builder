# {{NAME}}: lo que comparten todos los módulos

{{NAME}} es una web para {{REGION}} (oeste, sur, este, norte). **Quién la usa y para qué:** COMPLETAR en dos frases, con el equipo, la luz,
el movimiento y la conexión reales. Se publica como archivos estáticos en GitHub Pages (`/{{SLUG}}/`). La página no lleva claves y no pide nada
a otro dominio, salvo lo que diga el contrato.

## Código

- `web/src/contract.ts` y `docs/CONTRATO.md` mandan sobre cualquier encargo. Léelos enteros antes de escribir. Si algo no alcanza, avísalo: no los cambies.
- Escribe solo los archivos de tu módulo. No hagas commits, no publiques y no agregues dependencias.
- TypeScript estricto. Comprueba con `npx tsc --noEmit`, `npx vitest run` y una captura que hayas mirado.
- Usa tu propio puerto y, al terminar, detén solo tus procesos. El servidor es compartido: COMPLETAR procesos a la vez.
- Código sobrio: comentarios solo donde expliquen un porqué, sin restos de depuración.
- Ninguna credencial, ruta del servidor, correo ni nombre interno en archivos que se publican.

## Datos de muestra

COMPLETAR: carpeta, días disponibles y cómo se sirven en desarrollo. Los archivos temporales van en `trabajo/`.

## Estética

COMPLETAR colores, letra y dos webs hermanas para mirar. El mapa es el protagonista y los controles son instrumentos apoyados encima. Números grandes con
cifras tabulares y la unidad al lado. Contraste mínimo 4,5:1, zonas táctiles de 44 px, foco visible, `prefers-reduced-motion` respetado.
Textos en español latinoamericano neutro e inglés, cortos.

## Módulos

| Módulo | Archivos | Firma que entrega | Puerto |
|---|---|---|---|
| Mapa | `web/src/map/` | `createMap(container, region): MapView` | |
| Lógica | `web/src/lib/`, `web/src/nav/` | funciones puras con pruebas | |
| Interfaz | `web/src/ui/`, `main.ts`, `i18n/`, `style.css`, `index.html` | usa las dos anteriores | |
| Datos y cálculo | `pipeline/` | `almacen/data/manifest.json` | |

## Informe final de cada módulo

Qué quedó, qué comprobaste ejecutando y con qué resultado, qué no comprobaste y qué punto del contrato no cierra.
