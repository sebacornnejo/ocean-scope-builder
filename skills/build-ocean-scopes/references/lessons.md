# Errores conocidos

Casi todas las filas ocurrieron de verdad. Las que llevan un asterisco son riesgos documentados que se previnieron a tiempo. Lee la tabla antes de publicar y cuando algo no cierre.

## Datos y ciencia

| Síntoma | Causa | Prevención |
| --- | --- | --- |
| Corriente demasiado fuerte | Se sumó una componente que el producto total ya traía | Restar y comparar con el producto de referencia |
| Escalón fijo en la altura del mar | Defecto regional de la topografía media | Mirar el campo antes de usarlo; probar otra referencia |
| Un producto deja de actualizarse * | Identificador retirado | Anotar vigencia y revisar antes de la campaña |
| El mapa de anteayer cambió | La fuente reprocesa con más satélites | Volver a pedirlo y recalcular si cambió su versión |
| «No ocurrió» donde no hay dato | Falta un tercer estado | Tipo con «sin dato» explícito, en cálculo y en pantalla |
| Resultado de simulación incompleto sin error | El motor captura la excepción y sigue | Contar pasos y partículas al terminar |
| Partículas cruzadas entre sí | El motor devuelve otro orden, sobre todo hacia atrás | Identificador propio que viaja con cada una |
| Corrientes fuertes recortadas | Velocidad máxima por defecto del motor | Revisar y fijar todas las opciones |
| Comparación entre motores sin sentido | Cada uno leía un campo o una máscara distintos | Una sola función arma el campo de ambos |
| Remolinos mal clasificados | Umbral de confianza sin mirar la vida del seguimiento | Mostrar días seguidos y rotular los recientes |

## Pronósticos

| Síntoma | Causa | Prevención |
| --- | --- | --- |
| Confusión con la hora | Una sola hora, o la del equipo | Hora de la campaña y UTC con su día, y pruebas en otra zona |
| Pronóstico viejo que pasa por fresco | Se midió la hora de publicación | Medir desde el inicio de la corrida |
| El horizonte termina antes de lo prometido | Se bajó hasta el paso 48 para «48 horas» | Sumar demora, ciclo y separación de cron |
| Mapa que mezcla dos corridas | Se publicó una a medias | Publicar solo corridas completas |
| Ráfaga menor que el viento | El modelo las calcula por separado | Mostrar la mayor |
| Dirección con viento nulo | La fórmula siempre devuelve un ángulo | Escribir «calma» |

## Navegador y red

| Síntoma | Causa | Prevención |
| --- | --- | --- |
| Descarga lenta cancelada | Tiempo máximo total | Cortar solo por falta de avance |
| Se cuelga a mitad del archivo | El tiempo límite terminaba al recibir cabeceras | Vigilar también el cuerpo |
| Archivo ilegible | Se esperaba que Pages descomprimiera `.bin` | Descomprimir en la app |
| Página abierta que falla después de publicar | Pide archivos con la huella anterior | Conservar los del manifiesto previo y releer ante un 404 |
| Datos de un día con la fecha de otro | El título cambia antes que el campo | Marcar lo que se ve hasta que llegue el nuevo |
| Rumbo que no lleva al destino dibujado | Rumbo inicial de círculo máximo sobre una línea loxodrómica | Una sola definición para número, distancia y línea |
| Mapa que vuelve solo al barco | El seguimiento sigue activo al arrastrar | Pausar al mover y ofrecer retomar |
| Campo desplazado en latitudes medias | Mercator tratado como lineal | Malla subdividida o conversión por píxel |
| Región fuera de vista en el teléfono | El encuadre ignoró la hoja abierta | Descontar los paneles |
| Etiquetas encimadas | Muchas marcas juntas en el tiempo o el espacio | Selección por zoom y revisión de capturas |

## Servidor y operación

| Síntoma | Causa | Prevención |
| --- | --- | --- |
| Funciona a mano y no en cron | Otro `PATH`, otro Python, conda sin activar | Rutas completas y prueba con `env -i` |
| Script que no arranca | Se perdió el permiso de ejecución al copiar | Llamarlo con `bash ruta` |
| Nada se actualiza tras un corte | Índice vacío o truncado | Copia, reconstrucción y verificación al inicio |
| Hueco en el satélite tras una caída larga | Solo se pedían los últimos días | Pedir desde el primer faltante |
| Instalaciones que se rompen entre sí | Dos entornos creados a la vez | Uno por vez |
| Borrado peligroso | `rm -rf "$DIR"/*` con la variable vacía | `"${DIR:?}"` siempre, y rutas propias |
| «Terminó bien» sin publicar | Se confió en el código de salida del `push` | Comparar la página pública con la local |
| Republicación con el contenido anterior | La carpeta compilada no se actualizó | Copiar `dist` a `app` en el mismo paso |
| Un nombre de capa inesperado frena toda la publicación | Se valida al publicar y no al guardar | Validar en `agregar()`: falla solo esa fuente |
| El control externo dice «todo bien» con una fuente caída | Solo miraba avisos de nivel error | Fallar también con `download`, `compute` y `missing` |
| Todo se detiene porque otra persona llenó `/tmp` | Hasta un `<<EOF` de bash crea ahí un archivo | `TMPDIR` en una carpeta propia. Probarlo con `LD_PRELOAD` que devuelva «sin espacio» al crear en `/tmp` |
| Las pruebas llenaron un disco compartido | Decenas de repeticiones dejaron sus archivos intermedios | Trabajar en el disco grande, borrar en cada repetición y mirar `df` antes y después |
| Medición que tarda horas | Se abría el campo global | Recortar antes de calcular |
| Cálculos que se caen al azar, sin mensaje de Python | Dos hilos escribían NetCDF a la vez y la biblioteca no lo admite: 9 de 24 terminaban con código −11 | Un candado al leer o escribir, o procesos en vez de hilos. Registrar el código de salida y repetir decenas de veces, no una |

## Cuentas, nube y GitHub

| Síntoma | Causa | Prevención |
| --- | --- | --- |
| Dirección nueva que no resuelve | Un «no existe» guardado en el DNS local | Esperar cerca de media hora. No tocar el sistema |
| Resultado recién subido que falta | El almacén distribuido todavía no lo propagó | Responder «reintenta» y que la web insista |
| Lista de correos expuesta en la nube * | Se validaba a las personas en la función pública | La lista queda en el servidor privado; la web manda una huella, la respuesta es igual para todos y el enlace llega por correo |
| Todos pierden el acceso de golpe * | Un archivo de permisos vacío o ilegible se tomó como «nadie» | Vacío o ilegible cuenta como falla: no se revoca nada |
| 404 momentáneo al desplegar la función | Cambio de versión en curso | Reintento corto |
| `git` deja un archivo modificado tras conectarse | SSH agregó una línea al archivo de identidades | `CheckHostIP=no` y `UpdateHostKeys=no` |
| GitHub rechaza una llave | Ya está en otro repositorio | Una llave por repositorio |
| La entrada del portafolio desaparece | El sitio se genera desde otra fuente | Mensaje completo para quien lo mantiene |
| El control diario dejó de correr * | 60 días sin actividad | Revisarlo antes de la campaña |
| Enlaces rotos tras cambiar el nombre * | Pages no redirige | Decidir el nombre antes de difundir |

## Trato con la persona

| Síntoma | Causa | Prevención |
| --- | --- | --- |
| Textos con un español que no quiere | Se supuso la variedad por el país | Acordarla al inicio. Por defecto, neutro |
| Nombre descartado al final | Marca ajena o difícil en inglés | Comprobarlo antes de programar |
| Credencial a la vista | Se abrió un archivo heredado o se pegó en el chat | Listar solo nombres y pedir secretos en otra terminal |
| Teme haber roto el servidor | Se explicó con jerga | Decir primero el riesgo real y después cómo funciona |
| Promesa incumplida | Se dijo «funciona sola» el primer día | Decirlo después de varios días de registros |

Cuando aparezca un error nuevo, agrégalo aquí con síntoma, causa y prevención, y escribe una prueba.
