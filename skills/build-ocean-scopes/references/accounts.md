# Cuentas, permisos y dónde vive cada secreto

## Qué cuentas conviene tener activas

Pide solo las que el proyecto usa. Comprueba cada una con una descarga mínima antes de diseñar sobre ella. Los límites y productos cambian: confirma en la página oficial.

| Cuenta | Para qué | Costo | Qué queda en el servidor |
| --- | --- | --- | --- |
| [GitHub](https://github.com/) | Código, web publicada y control diario | Gratis en repositorios públicos | Una llave SSH por repositorio |
| [Copernicus Marine](https://data.marine.copernicus.eu/) | Altimetría, corrientes, temperatura, salinidad, color del mar, pronóstico oceánico | Gratis con registro | Archivo que crea `copernicusmarine login` |
| [NASA Earthdata](https://urs.earthdata.nasa.gov/) | PACE, VIIRS, MODIS, Sentinel-3 OLCI desde OB.DAAC y otros centros | Gratis con registro | Línea en `~/.netrc` |
| [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/) | ERA5 y otros reanálisis | Gratis con registro; hay que aceptar la licencia de cada producto | `~/.cdsapirc` |
| [ECMWF, datos abiertos](https://www.ecmwf.int/en/forecasts/datasets/open-data) | Pronóstico atmosférico y de oleaje | Gratis, sin cuenta, licencia CC BY 4.0 | Nada |
| [NOAA GFS en AWS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) | Pronóstico atmosférico global | Gratis, sin cuenta | Nada |
| [Cloudflare](https://dash.cloudflare.com/) | Buzón de pedidos: función, base y archivos con vencimiento | Plan gratuito | Un token limitado y la clave del buzón |

En los exploradores alcanza con GitHub y las cuentas de datos. El buzón solo hace falta si la web recibe pedidos. Quienes visitan la web nunca necesitan cuenta.

**Personas.** Anota quién es titular de cada cuenta, quién puede renovar una contraseña y a qué correo llegan los avisos de GitHub. Una cuenta personal que se cierra a mitad de una campaña detiene la plataforma.

## Cómo guardar un secreto

- En el servidor, fuera del repositorio: `~/.config/PROYECTO/`, carpeta con permiso 700 y archivos con 600.
- Lo escribe la persona en otra terminal, sin que pase por el chat. Este comando no lo muestra ni lo deja en el historial:

```bash
read -rs T && mkdir -p -m 700 ~/.config/PROYECTO && (umask 077; printf '%s' "$T" > ~/.config/PROYECTO/token) && unset T && echo guardado
```

- Comprueba que existe por su efecto: una llamada que responde bien, el tamaño del archivo o sus permisos. Nunca con `cat`.
- Un archivo heredado puede contener claves escritas en el código. Antes de mostrarlo, lista solo nombres de funciones y variables. Un filtro improvisado falla justo en el caso raro.
- Si un secreto quedó a la vista en un chat, un registro o un commit, avisa enseguida, sin repetirlo, y recomienda cambiarlo. Si la persona no puede cambiarlo, deja constancia del riesgo y asegúrate de que no aparezca en ningún archivo.

## Configurar cada fuente

**Copernicus Marine.** `copernicusmarine login` una vez. En contenedores se usan las variables `COPERNICUSMARINE_SERVICE_USERNAME` y `COPERNICUSMARINE_SERVICE_PASSWORD`. Prueba con `copernicusmarine describe` y una descarga de un día y una caja pequeña.

**Earthdata.** Una línea en `~/.netrc` para `urs.earthdata.nasa.gov`, con permiso 600. La persona tiene que autorizar en su perfil las aplicaciones de cada centro de datos. Prueba con un pedido parcial (`Range: bytes=0-99`): un 206 confirma el acceso sin bajar un archivo grande.

**Cloudflare.** Un token a medida, nunca la clave global. Permisos de cuenta: *Workers Scripts: Edit*, *D1: Edit*, *Workers KV Storage: Edit* y *Account Settings: Read*. Limítalo a esa cuenta y ponle vencimiento posterior a la campaña si la persona acepta renovarlo. Después de desplegar, el servidor de cálculo solo necesita la clave propia del buzón, que se genera al azar.

**GitHub.** Llaves de despliegue por repositorio. Los pasos están en [GitHub](github.md).

## Prueba de que el acceso alcanza

Para cada cuenta registra la fecha, el producto probado, el último día disponible y cuánto tardó. Es la evidencia que evita descubrir en el mar que un producto se retiró. Revisa la página de cada producto y anota si tiene fecha de cierre o versión de reemplazo.
