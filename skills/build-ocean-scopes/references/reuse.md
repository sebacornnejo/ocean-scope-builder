# Partir de una plataforma que ya existe

Los dos repositorios de origen son públicos y sirven como referencia viva: [dyswa-scope](https://github.com/sebacornnejo/dyswa-scope) y [driftswa-scope](https://github.com/sebacornnejo/driftswa-scope). Antes de copiar código en un proyecto de otra persona u organización, comprueba si el repositorio tiene licencia. Sin una licencia, pide permiso o escribe tu versión a partir del método.

## Qué se reutiliza

| Pieza | Dónde mirar | Cambia |
| --- | --- | --- |
| Geodesia, lectura de coordenadas, unidades | `web/src/nav/` | Casi nada |
| Descarga resistente | `web/src/data/net.ts` | Nada |
| Formato de campo | `pipeline/codec.py`, `web/src/data/codec.ts` | Transformaciones nuevas |
| Base del mapa: cámara, campo, partículas, retícula, etiquetas, gestos | `web/src/map/` | Región, capas |
| Barco, coordenadas a mano, precisión | `web/src/ui/{boat,bridge,fix}.ts` | Nada |
| Leyenda, avisos, ajustes, estado | `web/src/ui/{legend,notices,settings,state}.ts` | Textos |
| Diccionarios tipados | `web/src/i18n/` | Contenido |
| Almacén, corrida y publicación | `pipeline/{almacen,operar}.py`, `pipeline/{diario,publicar}.sh` | Fuentes |
| Cola de pedidos | `driftswa-scope/buzon/` | Reglas |
| Reglas, cifrado, resultados, exportación | `driftswa-scope/web/src/lib/` | Parámetros |
| Trayectorias y selección | `driftswa-scope/web/src/map/{tracks,strands,pick,clock}.ts` | Estilos |

Las plantillas de este skill ya traen versiones generales del almacén, la corrida, la publicación, el contrato y el formato.

## Cómo hacerlo

1. **Copia** `web/` a un repositorio nuevo, sin su historia ni su carpeta de datos.
2. **Poda primero.** Borra lo que no aplica antes de agregar nada. Para pasar de explorador a simulador salieron las capas, la ruta, la ficha, el reloj, el modelo de datos, la lista de remolinos y la imagen de portada.
3. **Compila en verde** con lo que quedó. Es la línea de base.
4. **Cambia identidad:** nombre, título, descripción, imagen para compartir, enlaces, claves de `localStorage` y nombres de archivos exportados.
5. **Cambia región:** contrato, límites de cámara, costa, isobatas, lugares, retícula y lectura de coordenadas sin hemisferio.
6. **Escribe el contrato nuevo** y solo entonces los módulos nuevos.
7. **Busca restos** del proyecto anterior en todo el árbol, sin olvidar comentarios, pruebas y metadatos.

Prefijos distintos en `localStorage` importan: dos plataformas del mismo usuario de GitHub Pages comparten dominio y también ese almacenamiento.

## Cambiar de región

- Costa e isobatas: vuelve a extraerlas de la batimetría completa. Comprueba pasos angostos, islas y estuarios a la vista.
- Isobata que importa para la pregunta: cambia de un mar a otro. El borde de plataforma no está a 200 m en todas partes.
- Hemisferio: el signo de los ciclones, los textos norte y sur, y la suposición al leer coordenadas incompletas.
- Antimeridiano y latitudes altas: Mercator y las cajas `oeste < este` dejan de servir. Trátalo como un cambio de arquitectura.
- Rango de color: recalcúlalo con percentiles de un mes de la región.
- Atraso y cobertura satelital por nubes y estación del año.

## Compartir datos entre plataformas

Si dos corren en el mismo servidor, una descarga y la otra lee. La segunda conserva su propia descarga como respaldo y comprueba la fecha antes de confiar. Cada una mantiene su repositorio, su llave, su candado y su registro: apagar una no detiene a la otra.
