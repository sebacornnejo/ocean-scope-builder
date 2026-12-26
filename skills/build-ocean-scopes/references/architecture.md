# Arquitectura

## Dos patrones

**Explorador estático.** Todos ven lo mismo y cambia cada pocas horas.

```
fuentes ──▶ servidor de cálculo ── git push ──▶ rama gh-pages ──▶ GitHub Pages ──▶ navegador
             cron, 2 a 4 veces por día           un solo commit
```

**Simulador a pedido.** Cada quien pide un cálculo distinto.

```
navegador ──pedido──▶ buzón en la nube ◀──consulta cada 10 s── servidor de cálculo
          ◀─resultado─ (función + base + archivos que vencen)   ──resultado──▶
la app: archivos estáticos en GitHub Pages
```

En ambos el servidor de cálculo inicia todas las conexiones. Puede estar detrás de una VPN o de un cortafuegos y no necesita permisos de administrador. Si se apaga, la web sigue en línea.

## Por qué estas piezas

| Decisión | Motivo | Cuándo cambiarla |
| --- | --- | --- |
| Archivos estáticos en GitHub Pages | Gratis, estable, con HTTPS y red de distribución. No hay nada que atender | Datos privados, más de 1 GB publicado o tráfico cercano a 100 GB al mes |
| El navegador dibuja el campo | Un archivo de 40 KB sirve para todos los zooms, para la leyenda y para leer el valor bajo el barco. Una pirámide de imágenes pesa mucho más y no trae valores | Rásteres de cientos de millones de celdas |
| Un binario por capa y día | Se baja solo lo que se mira y el caché funciona | Pronósticos livianos: una corrida entera por archivo ([meteorología](weather.md)). Series largas en un punto: agrega un archivo por punto o por estación |
| Huella del contenido en el nombre | La app puede conservar lo descargado entre visitas y nunca mezcla versiones | Nunca |
| Buzón con función, base y archivos que vencen | El servidor no se expone y los pedidos sobreviven a sus caídas | Cálculos de menos de un segundo: pueden correr en el navegador |
| Sin framework de interfaz | Menos peso y menos piezas que envejecen. Un ayudante de 80 líneas para crear elementos alcanza | Formularios muy grandes o un equipo que ya domina uno |
| Sin mapa base de terceros | Costa e isobatas propias en unos 66 KB comprimidos. No depende de claves, cuotas ni otra conexión | Navegación en puerto, donde hace falta cartografía oficial |

Descarta de entrada, salvo motivo fuerte: túneles desde el servidor, carpetas públicas de Drive como base de datos, claves de API en el navegador y un agente de IA dentro de la operación diaria.

## Dimensionar antes de construir

1. Mide un día real de cada producto recortado a la región, ya codificado.
2. Corre `scripts/budget.py` con esos números. Referencia del explorador: 37 KB por día de corrientes a 1/8°, 13 KB de altura del mar, 60 KB de temperatura, 155 KB de clorofila a 4 km; primera visita de unos 560 KB con mapa, letra y corriente.
3. Suma el disco: ventana guardada, descargas intermedias, copia publicada y repositorio local de publicación. Compáralo con el espacio libre y deja holgura.
4. Si hay cálculos a pedido, mide el caso máximo con dos corridas a la vez: segundos, memoria y tamaño del resultado. Los límites salen de ahí. Referencia del simulador: 4000 trayectorias por pedido en total, sumando corridas, 80 a 100 s con dos pedidos máximos juntos, menos de 45 KB para ver el resumen y hasta 1 MB completo.

## Límites de los servicios gratuitos

Consultados el 26 de diciembre de 2026. Confírmalos antes de prometer.

| Servicio | Límite que importa |
| --- | --- |
| [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) | Sitio de hasta 1 GB, 100 GB al mes y 10 compilaciones por hora (los dos últimos, orientativos), despliegue de hasta 10 min |
| [Cloudflare Workers](https://developers.cloudflare.com/workers/platform/limits/) | 100 000 pedidos por día y 10 ms de CPU por pedido: la función valida y reparte, no calcula |
| [Workers KV](https://developers.cloudflare.com/kv/platform/limits/) | 1000 escrituras y 100 000 lecturas por día, 25 MiB por valor |
| [D1](https://developers.cloudflare.com/d1/platform/pricing/) | 5 millones de filas leídas y 100 000 escritas por día |

De las 1000 escrituras diarias sale el límite de pedidos: con tres partes por resultado, 60 pedidos gastan 180.

## Carpetas

```
web/          app: contract.ts, map/, ui/, nav/, data/, i18n/, config/, tests/
pipeline/     descarga, cálculo, almacén, publicación
docs/         contrato y ciencia
buzon/        solo si hay pedidos
reglas.json   límites y opciones compartidas, solo si hay pedidos
.github/      control externo diario
```

Fuera del repositorio: `almacen/`, `publicacion/`, `registro/`, `estado/`, `trabajo/`, `interno/`. Todo se puede rehacer, salvo `interno/`, donde van estudios y notas que no se publican.

## Servidor sin permisos de administrador

- Entornos de conda separados por incompatibilidad de versiones. Un programa orquesta y llama a los otros por su ruta completa.
- Crea los entornos de uno en uno: dos instalaciones simultáneas pelean por la misma caché.
- Un sistema viejo puede no correr herramientas nuevas. Si la utilidad oficial de despliegue no funciona, la API REST suele alcanzar.
- El `cron` de usuario basta para todo. Los servicios permanentes se relanzan cada minuto y salen si ya hay uno.
