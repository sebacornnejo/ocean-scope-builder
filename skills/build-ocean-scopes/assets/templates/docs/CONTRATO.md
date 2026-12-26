# Contrato de {{NAME}}

Tipos: `web/src/contract.ts`. Este documento explica lo que los tipos no dicen.

## Recorrido de un dato

```
fuente ──▶ pipeline/fuentes.py ──▶ operar.py ──▶ almacen/data ──▶ publicar.sh ──▶ rama gh-pages ──▶ navegador
```

## Convenciones

- Región: {{REGION}} (oeste, sur, este, norte). Longitudes de -180 a 180. Tiempo siempre en UTC, ISO 8601 con `Z`.
- Claves de tiempo: ver `web/src/time.ts`. En pantalla, hora de la campaña ({{ZONE}}) y UTC, cada una con su día.
- Unidades base: m/s, °C, m, km solo donde lo diga el nombre. La conversión a la unidad elegida se hace al mostrar.
- Campos: fila 0 al norte, centro de celda, 0 = sin dato. Formato en `pipeline/codec.py` y `web/src/codec.ts`.
- Nombres de archivo con huella del contenido: un nombre nunca cambia de contenido. Lo único que se relee es `manifest.json`.

## Capas

| Id | Qué es | Fuente y producto | Unidad | Rango de color | Atraso normal | KB por día |
|---|---|---|---|---|---|---|
| {{LAYERS}} | COMPLETAR, una fila por capa | COMPLETAR | m/s | | | |

## Avisos

`stale`, `missing`, `download`, `compute` y `manual`. Un aviso dice qué pasa, desde cuándo y qué se está mostrando.

## Qué pasa cuando algo falla

COMPLETAR por fuente: qué ve la persona, qué hace la corrida siguiente y cuándo se avisa a quien mantiene.
