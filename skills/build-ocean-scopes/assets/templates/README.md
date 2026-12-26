# {{NAME}}

[Español](#español) · [English](#english)

## Español

COMPLETAR: qué muestra, para qué región y para quién, en dos frases. Está en <https://{{OWNER}}.github.io/{{SLUG}}/>.

No reemplaza la información oficial: cartas y avisos a los navegantes en el mar, servicio meteorológico en tierra.

### Cómo funciona

```
servidor de cálculo ── git push ──▶ rama gh-pages ──▶ GitHub Pages ──▶ navegador
```

El servidor solo sale hacia afuera: no recibe conexiones. La web son archivos estáticos. Las credenciales viven solo en el servidor, fuera del repositorio.

| Carpeta | Qué hay |
|---|---|
| `web/` | la app |
| `pipeline/` | descarga, cálculo y publicación |
| `docs/` | contrato entre las partes |
| `.github/workflows/` | control diario de que los datos estén frescos |

### Desarrollo

```
python pipeline/operar.py --sin-publicar     # arma los datos
cd web && npm ci && npm run dev
```

Para publicar: copiar `web/dist/` a `app/` y ejecutar `pipeline/publicar.sh`.

### Datos y agradecimientos

COMPLETAR con cada producto, su DOI y su licencia.

## English

TO COMPLETE: same sections and links as the Spanish version.
