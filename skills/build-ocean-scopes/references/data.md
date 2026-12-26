# Datos y corrección científica

## Elegir un producto

Para cada variable completa esta ficha en el contrato, con valores medidos y no copiados de la documentación:

- identificador exacto, versión y enlace con DOI o licencia;
- tipo: observación, análisis, reanálisis o pronóstico. La web lo dice con esa palabra;
- resolución, niveles y paso de tiempo;
- a qué hora aparece el dato nuevo y con cuántos días de atraso normal;
- si los días pasados se reprocesan, y cuándo;
- fecha de retiro anunciada. Una campaña a dos meses necesita productos vigentes entonces;
- qué incluye cada variable: componentes, nivel, promedio temporal, convención de signos;
- KB por día en la región, codificado.

Baja un día y míralo antes de escribir el lector. Dibuja el campo, compara el rango con lo que se espera en la zona y busca escalones, rayas y máscaras raras.

## Errores que más engañan

| Trampa | Cómo se detecta | Qué hacer |
| --- | --- | --- |
| Sumar una componente que ya estaba incluida | Resta las componentes y compara con el producto de referencia: si coincide con correlación 1, ya venían sumadas | Obtener cada parte por resta. Caso real: la corriente total de GLOBCURRENT ya trae Ekman y marea |
| Lo contrario: falta una componente | Lee los atributos y compara con el conjunto «total» del mismo producto | Sumarla explícitamente. Caso real: la salida de corriente de GLORYS12 no trae marea ni oleaje |
| Referencia media con defectos regionales | Un escalón que no se mueve con los días | Cambiar la topografía media. Caso real: un salto de unos 17 cm en la plataforma patagónica |
| Fecha del archivo tomada como fecha del dato | Hay dos fechas en el nombre: la del dato y la de producción | Leer la del dato. La de producción sirve para saber que hay que recalcular |
| Hora de validez del mapa diario | Lee el intervalo de cobertura en los atributos | Un mapa «del día D» puede estar centrado a las 00 UTC de D |
| Producto casi homónimo o retirado | Compara con la fuente original y busca la fecha de cierre | Fijar el identificador en un solo lugar |
| Filas en orden distinto | Latitudes de sur a norte en unas fuentes y de norte a sur en otras | Normalizar al codificar y probar con un campo asimétrico |
| Datos junto a la costa | La interpolación arrastra ceros o vacíos | Ignorar celdas sin dato y extender el campo dos o tres celdas solo para integrar trayectorias |

## Contrastar un número

Todo valor que se muestra pasa por al menos una comparación que no comparta código:

1. **Codificación.** Ida y vuelta: el error debe quedar por debajo de medio escalón, con 254 escalones entre el mínimo y el máximo.
2. **Contra el original.** Interpola la fuente en varios puntos y compáralos con lo que lee la web. Informa correlación, error medio y máximo.
3. **Contra otra implementación.** Una integración escrita aparte, simple y lenta. En trayectorias: RK4 con paso de 5 minutos. Los motores deben quedar a menos de 1 km de mediana tras 10 días.
4. **Contra la literatura.** Signos, magnitudes y errores típicos con cita. Usa artículos leídos, no recordados.
5. **En el mapa.** Lee el color en cinco puntos de distinta latitud y compáralo con el valor. Detecta desfases de media celda.

Cuando dos resultados difieran, decide por qué antes de elegir uno. Si la diferencia es deliberada, escríbelo en la documentación.

## Decir lo que el dato es

- Cada valor lleva la fecha real de su dato. Si se muestra un día anterior porque falta el actual, se ve.
- Distingue «sin dato» de «cero» y de «no ocurrió». Una ficha que dice «no ingresó agua» donde no hay corriente está mintiendo.
- Los satélites muestran su cobertura en porcentaje. Un producto con huecos rellenados se presenta como tal.
- Lo exploratorio lleva esa palabra y el motivo. Una combinación sin respaldo se bloquea con explicación.
- La incertidumbre se muestra con números del mismo tipo de sistema: por ejemplo, separación media entre boyas simuladas y reales a 1 y 3 días. Aclara si no hay validación en la región.
- «No reemplaza la carta náutica ni los avisos a los navegantes» aparece al entrar, en la ficha y en el README. En derivas: «no sirve para búsqueda y rescate».

## Descargar sin sorpresas

- Pide solo la caja, los niveles y las variables que se usan.
- Cada descarga corre en un proceso aparte con tope de tiempo. Las bibliotecas de los proveedores pueden colgarse sin error.
- Tres intentos con espera creciente. Después, aviso y a seguir con lo demás.
- Abre cada archivo bajado y lee un bloque antes de darlo por bueno.
- Rechaza un campo con menos de 20 % de celdas con dato, salvo en satélites sin relleno: un archivo válido puede venir vacío.
- Escribe en un temporal y renombra al final. Un corte deja el archivo anterior.
- Pronósticos: baja la versión nueva entera en su carpeta y cambia el puntero al terminar. Nadie lee una mezcla de dos corridas.
- Guarda lo último que escribió el proceso al cortarlo por tiempo: es la única pista de dónde se colgó.
- Vuelve a pedir los días que la fuente reprocesa. En altimetría casi en tiempo real conviene a los 3 y a los 6 días.
- Si otra plataforma del mismo servidor ya tiene el dato, léelo de ahí y deja la descarga como respaldo.

## Guardar

- Días recientes en enteros de 16 bits con escala fija, un archivo por día: ocupan una fracción y se leen con `mmap`.
- Ventana deslizante: se borra lo que ningún cálculo usa. La poda solo toca carpetas y nombres que reconoce.
- Un solo índice con candado, reemplazo atómico y copia.

## Diagnósticos útiles en campaña

- **Corrientes y altura del mar:** a dónde me lleva y dónde están los frentes.
- **Remolinos:** contorno, centro, trayectoria, polaridad y confianza. Marca los que tienen pocos días de seguimiento como recientes. Revisa que el seguimiento sea por superposición de contornos y que no salte entre remolinos.
- **Transporte:** origen del agua, FTLE, retención, cruce de una isobata. Define la frontera que importa para la pregunta: en la plataforma argentina, los 200 m y solo los ingresos.
- **Satélite del día:** pasadas de varios sensores, con y sin compuesto de tres días.
- **Bajo el barco:** todos los valores en la posición, con distancia y rumbo a la isobata y al remolino más cercano.

Cada capa necesita una frase para quien navega y una explicación más larga para quien quiere saber cómo se hizo.
