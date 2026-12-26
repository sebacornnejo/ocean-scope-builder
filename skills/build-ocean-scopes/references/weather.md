# Llevarlo a la meteorología

El método no cambia: contrato, archivos livianos, servidor que solo sale, avisos y prueba en público. Cambian el tiempo, las unidades y el riesgo de quien decide con la pantalla.

Esta guía se apoya en productos consultados el 26 de diciembre de 2026. Las dos plataformas de origen son oceánicas: trata este documento como punto de partida y comprueba cada fuente con una descarga.

## Qué cambia frente al océano

| Tema | Océano | Atmósfera |
| --- | --- | --- |
| Ritmo | Un campo por día | Ciclos cada 6 o 12 h, con pasos de 1 a 3 h |
| Pregunta | Dónde está la estructura hoy | Cuándo llega y cuánto dura |
| Tiempo | Fecha del dato | Dos tiempos: **inicio** de la corrida y **validez** |
| Vigencia | Días | Horas. Una corrida de ayer ya es vieja |
| Dirección | La corriente «va hacia» | El viento «viene de» |
| Extremos | Suaves | La lluvia necesita una escala no lineal |
| Peso | Decenas de KB por día | Multiplicado por los pasos de tiempo |

## Fuentes sin costo

| Fuente | Qué ofrece | Acceso |
| --- | --- | --- |
| [ECMWF, datos abiertos](https://www.ecmwf.int/en/forecasts/datasets/open-data) | Pronóstico global a 0,25° y, desde octubre de 2026, IFS también a 0,1°; oleaje y ensambles | Sin cuenta, CC BY 4.0. Cliente [`ecmwf-opendata`](https://github.com/ecmwf/ecmwf-opendata), con espejos en la nube |
| [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) | Global a 0,25°, 4 ciclos por día | Sin cuenta, S3 público |
| [SMN Argentina, WRF](https://registry.opendata.aws/smn-ar-wrf-dataset/) | Cono sur a 4 km, 72 h, inicios a las 00 y 12 UTC. Temperatura, humedad, viento y lluvia horarios | Sin cuenta, S3 público, CC BY 2.5 AR |
| [GOES](https://registry.opendata.aws/noaa-goes/) | Imagen cada 10 min del disco completo, 16 canales, rayos | Sin cuenta, S3 público |
| [ERA5](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) | Reanálisis horario para contexto y climatología. No es pronóstico | Cuenta del CDS |

**Qué trae cada una.** Antes de prometer una variable, abre un archivo. En el WRF del SMN que revisamos hay viento en magnitud y dirección y presión de superficie, sin ráfaga ni presión a nivel del mar, y pesa 37 MB por hora de pronóstico. Si piden ráfaga y presión, empieza con GFS y suma WRF para el detalle del viento. Un modelo a 0,25° tiene un punto cada 25 km: dilo, porque no ve cada valle.

**Descarga parcial.** Junto a cada GRIB2 de GFS hay un `.idx` con la posición de cada mensaje. Busca el texto exacto (`:UGRD:10 m above ground:`), pide ese tramo con `Range` y exige respuesta 206: bajan 4 MB por paso en lugar de 500. En ECMWF el índice cumple la misma función y el cliente lo usa solo. GRIB guarda el campo global: recorta después de bajar. Para leerlo hace falta `eccodes`, que se instala con conda sin permisos de administrador. Comprueba la hora de validez dentro del archivo y no por su nombre.

`scripts/scaffold.py --forecast` crea un proyecto con todo esto resuelto para viento, ráfaga y presión. Tarda cerca de un minuto en bajar 60 h.

Prueba cada servidor desde donde va a correr. Que responda desde tu equipo no dice nada de la red de la institución. Deja configurado un espejo: el de GFS en Google (`https://storage.googleapis.com/global-forecast-system`) usa las mismas rutas que el de AWS.

## El tiempo en el contrato

El manifiesto no cambia de forma. Cambia la clave de tiempo, siempre en UTC:

| Clave | Uso |
| --- | --- |
| `2026-12-26` | Dato diario |
| `2026-12-26T12` | Corrida entera en un archivo por capa, con una banda por paso (`u+036`) |
| `2026-12-26T12+036` | Un archivo por capa y paso |

Elige por peso. Hasta unos 150 KB por corrida conviene el archivo único: se baja al abrir y después se puede perder la señal. En una región de 8° por 7°, 60 h de viento, ráfaga y presión pesan 42 KB en 3 archivos. Con regiones grandes, un archivo por paso y bajar primero las próximas 12 h. `assets/templates/web/src/time.ts` lee las tres formas.

- **Horizonte.** «Las próximas 48 horas» no son los pasos 0 a 48: al publicarse, la corrida ya tiene unas 4 h, y llega a 10 u 11 antes de la siguiente. Último paso = horizonte pedido + demora + ciclo + separación de cron. Para 48 h con GFS, 60.
- **Las dos horas, juntas.** Hora de la campaña y UTC, cada una con su día y su nombre: «sáb 26 dic 21:00, hora argentina · dom 27 dic 00:00 UTC». Debajo, más pequeño, el inicio: «corrida sáb 12 UTC, +12 h». La hora del equipo no se usa, porque puede estar mal puesta.
- **Corridas completas.** Una corrida a medias no se publica. Conserva la anterior para comparar y para quien tiene la página abierta.
- **Edad.** Se cuenta desde el inicio de la corrida y no desde la publicación. Con ciclos de 6 h, avisa a las 15 h. `check_site.py --max-data-age-hours 15` lo controla desde afuera, cuatro veces por día.
- **Presupuesto.** En `budget.py`, usa `--days` como cantidad de corridas publicadas y el peso de una corrida entera por capa.

## Variables y trampas

- **Viento.** Guarda `u` y `v`. La dirección meteorológica es `(270 - atan2(v, u)·180/π) mod 360`, desde donde viene. Prueba con los cuatro vientos puros antes de dibujar. Nunca interpoles la dirección en grados: entre 350 y 10 da 180. Con menos de 0,5 m/s la fórmula devuelve un número sin sentido: escribe «calma». Usa un rango fijo y simétrico, para que el cero se conserve. Con ±50 m/s cada escalón es de 0,4 m/s; si la zona no llega a 30, un rango menor mejora la dirección con viento flojo.
- **Modelos regionales.** WRF usa grilla Lambert: `lon` y `lat` son matrices. El formato de campo exige grilla regular, así que interpola antes de codificar. Si los componentes vienen alineados con la grilla, gíralos a norte verdadero. Si la fuente entrega magnitud y dirección, conviértelas a `u` y `v` antes de interpolar.
- **Lluvia.** Averigua si es acumulada desde el inicio, por intervalo o tasa. GFS publica las dos acumulaciones con el mismo nombre (`APCP`, 6-12 h y 0-12 h) y ECMWF acumula desde el inicio, en metros. La lluvia por intervalo sale de restar pasos. Recorta negativos pequeños de redondeo y nunca restes entre corridas distintas.
- **Ráfaga** no es viento medio. Muéstralas con nombres distintos. El modelo puede dar una ráfaga menor que el viento medio (en nuestra prueba, una de cada siete celdas): muestra la mayor de las dos.
- **Presión.** Para el mapa, la reducida a nivel del mar (`PRMSL` o `msl`). La de superficie (`PRES:surface`) es la que marca un barómetro en el lugar; en zona de montaña varía cientos de hPa y no entra bien en 8 bits. Aclara cuál es. Isobaras cada 4 hPa sobre el campo. En altura, geopotencial dividido por 9,80665 para obtener metros.
- **Temperatura** en kelvin en casi todos los archivos.
- **Convección.** CAPE y CIN describen el ambiente, no anuncian una tormenta. Escríbelo así.
- **Escalas.** Viento, ráfaga y presión entran bien en escala lineal. Lluvia con cortes por clases o raíz cuadrada. Agrega la transformación en los dos lados del formato, con su prueba.
- **Satélite.** Los canales térmicos van de día y de noche; el visible, solo de día. La proyección geoestacionaria hay que llevarla a longitud y latitud. Un topo alto se ve desplazado hacia el borde del disco.
- **Ensambles.** Muestra probabilidad de superar un umbral útil para la campaña y no solo la media, que borra los extremos.

## Mapa tierra adentro

Costa e isobatas no alcanzan. Suma límites de provincias o departamentos, localidades, rutas principales y relieve suave. [Natural Earth](https://www.naturalearthdata.com/) es de dominio público y cubre los límites y ciudades; el instituto geográfico de cada país suele ofrecer más detalle. Simplifica hasta unos 100 KB.

## Unidades

Nudos y m/s para viento, con km/h si el equipo es terrestre; hPa; mm; °C; pies o metros en altura, según quién lea. La persona elige y la web recuerda. Escala Beaufort como apoyo, con texto.

## Campañas típicas

| Campaña | Lo que necesitan en la primera pantalla | Extra útil |
| --- | --- | --- |
| Radiosondeo | Viento en niveles, hora de validez, ventana de lanzamiento | Trayectoria prevista del globo, sondeo observado contra previsto |
| Tormentas | Ambiente, satélite y rayos recientes | Distancia y rumbo desde el móvil a la celda, tiempo de viaje |
| Avión o dron | Techo, viento en altura, engelamiento | Corte vertical por la ruta |
| Barco | Viento, ráfaga y oleaje sobre la ruta | Serie en la posición |
| Red de estaciones | Observado contra pronosticado | Estado de cada estación y hora del último dato |

El simulador a pedido se adapta bien a trayectorias de globos, parcelas de aire y plumas: cambia el motor y se conservan buzón, límites, formato y ficha. Para una sonda se necesita además velocidad de ascenso, altura de estallido y descenso con paracaídas.

## Seguridad de las personas

- La plataforma acompaña y no emite alertas. Enlaza al servicio meteorológico oficial del país desde la primera pantalla y desde cada capa de tiempo severo.
- No uses «alerta», «aviso meteorológico» ni los colores oficiales de alerta para productos propios.
- Una imagen de satélite o radar muestra su hora en grande. Una animación detenida sin fecha es peligrosa.
- Si la corrida es vieja, dilo sobre el mapa y no solo en un panel.

## Comprobaciones propias

1. Compara un paso en tres puntos con otra herramienta (`grib_get -l lat,lon,1`) y con el visor oficial del modelo, a la misma validez. La diferencia no supera medio escalón.
2. Compara contra una estación conocida durante dos días. Informa sesgo y error medio.
3. Verifica un viento norte puro: la flecha apunta al sur y la lectura dice 0° o 360°.
4. Suma la lluvia por intervalos y compárala con el acumulado del modelo.
5. Borra un paso de la corrida nueva y comprueba que la web sigue en la anterior.
6. Recorre un cambio de día en UTC con el equipo en otra zona horaria, por ejemplo con `TZ=Asia/Tokyo` en las pruebas.
7. Publica una corrida de hace varios días en una copia y comprueba que el control externo falla.
