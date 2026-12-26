# Operación desatendida

La meta es que nadie tenga que mirar. Los ejemplos ejecutables están en `assets/templates/pipeline/`.

## La corrida diaria

1. Revisa lo guardado: cada archivo se compara con la huella de su nombre. Lo dañado sale del índice y se vuelve a hacer.
2. Cada fuente corre por separado, con tope de tiempo, en su propio proceso.
3. Se calcula solo lo que falta o lo que cambió en la fuente. Repetir la corrida no repite trabajo.
4. Se borra lo viejo.
5. Se arma el manifiesto con los avisos y se publica.
6. Lo lento va al final y publica otra vez. Un satélite demorado no retrasa las corrientes.
7. El registro termina con una línea: «todo bien» o «con fallas en …».

Varias corridas por día, separadas de las horas en que la fuente publica, valen más que una sola a la hora exacta.

## Cron

- Cron usa la hora del servidor y las fuentes publican en UTC. Compruébala con `date` y convierte. Escribe los registros en UTC, igual que el manifiesto.
- Escribe rutas completas. Cron no activa conda, tiene otro `PATH` y puede encontrar un Python viejo del sistema.
- Prueba con el entorno de cron antes de confiar: `env -i HOME="$HOME" PATH=/usr/bin:/bin bash pipeline/diario.sh`.
- Respalda la tabla actual (`crontab -l > respaldo.txt`), agrega tus líneas al final y compara. Las demás líneas no se tocan.
- `flock` evita dos corridas juntas y se libera solo si el proceso muere o el equipo se reinicia.
- `nice` y un tope de hilos: el servidor es compartido.
- `timeout` general y uno por paso. Al vencer se mata el grupo de procesos entero, con sus hijos. También cuando a la corrida la cortan desde afuera.
- Una línea horaria «ponerse al día» actúa solo si hace más de 10 horas que no se publica (7 en un pronóstico de 6 en 6 horas). Cubre reinicios y cortes largos.

## Resistir apagones

| Qué se rompe | Cómo se evita o se repara |
| --- | --- |
| Archivo vacío o cortado | Escribir en temporal, `fsync`, renombrar. Verificar huella al arrancar |
| Índice dañado | Copia del índice; si falla, reconstruir desde el manifiesto publicado |
| Descarga original truncada | Abrir y leer un bloque; si falla, borrar para bajar de nuevo |
| Repositorio local con objetos corruptos | Es descartable: se rehace y se reintenta |
| Candados de git que quedaron | Se borran al empezar, con la publicación ya protegida por su propio candado |
| Carpetas de trabajo a medias | Se limpian si tienen más de unas horas |
| Hueco de varios días | Pedir desde el primer día faltante de la ventana, no «los últimos tres» |

## Avisos

- Un código por situación: `stale`, `missing`, `download`, `compute`, `cloudy`, `manual`. El texto lo escribe la web en cada idioma.
- Un aviso se apaga solo cuando la causa desaparece.
- Los umbrales se miden en horas desde la fecha del último dato, no desde la publicación.
- Sube a error después de varios días, u horas en un pronóstico. Un atraso normal de la fuente no es un aviso.
- La web agrega los suyos: datos de más de 36 h, sin conexión, archivo que no bajó, sin WebGL2.
- El equipo puede escribir uno a mano en `avisos.json`. Si está mal escrito se ignora: no puede detener la publicación.

## Vigilar desde afuera

Un trabajo programado de GitHub Actions lee la web publicada, mide la edad del dato además de la edad de la corrida, y falla si los datos envejecieron, si falta un archivo, si una fuente está caída (`download`, `compute` o `missing`) o si hay cualquier aviso de error. GitHub manda un correo. Vigila desde fuera del servidor: si el servidor se cae, no puede avisar.

GitHub puede demorar los horarios en momentos de mucha carga y [desactiva los trabajos programados](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) de un repositorio público tras 60 días sin actividad. Revísalo una semana antes de la campaña. Comprueba también que el correo llega a alguien.

## Disco

- Ventana fija en días para cada carpeta: datos crudos, almacén, publicación, registros.
- `gh-pages` siempre con un solo commit y limpieza del repositorio local. Con historia, 50 MB por publicación llenan todo en semanas.
- Registros con rotación por tamaño o por edad.
- Antes de cada archivo crudo comprueba el espacio libre, y al terminar compara el tamaño con `Content-Length`.
- Calcula el máximo teórico y compáralo con lo medido después de una semana.

## Mejorar algo que ya funciona

1. Anota versión, horario de la próxima corrida y estado actual.
2. Trabaja en una copia. Reemplaza los archivos de una vez, nunca a medio escribir mientras puede empezar una corrida.
3. Conserva el comportamiento normal y agrega el caso nuevo.
4. Ensaya la falla en la copia: índice vacío, archivo cortado, proceso muerto, diez días sin red.
5. Haz una corrida real en el entorno de cron y compárala con la anterior.

## Convivir con el servidor

- Solo conexiones de salida, sin puertos abiertos, sin cambios en el sistema y sin usar el almacenamiento de otras personas.
- Comprueba con `ss -ltnp` que no quedó nada escuchando. Detén solo procesos propios, por su número.
- Si la persona no administra el equipo, ofrécele un texto breve para quien sí: qué corre, con qué usuario, a qué horas, cuánto usa, hacia dónde sale y cómo se apaga.
- Explica en palabras simples lo que suene a riesgo. Una dirección nueva puede tardar en resolverse por el caché de DNS: se espera, no se toca la configuración.

## Revisiones

| Cuándo | Qué mirar |
| --- | --- |
| A los 3 o 4 días | Registros sin fallas, avisos, control externo, disco |
| Dos semanas antes | Vigencia de productos, cuentas, espacio, trabajo programado activo, prueba en el teléfono |
| Al terminar la campaña | Qué se usó, qué faltó, qué se apaga y qué se archiva |

Di «queda operativa» cuando pasaron al menos tres días de corridas automáticas sin intervención. Antes, di lo que hay: publicada, probada y en observación.
