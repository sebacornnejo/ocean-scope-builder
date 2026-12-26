# Simulaciones a pedido

Para cuando la web recibe parámetros y devuelve un cálculo. Código completo: [driftSWA Scope](https://github.com/sebacornnejo/driftswa-scope), carpetas `buzon/`, `pipeline/` y `web/src/lib/`. El contrato de partida está en `assets/templates/pedidos/`.

## Piezas

1. **Web estática.** Arma el pedido, lo valida con las mismas reglas que el servidor, lo envía y guarda un borrador.
2. **Buzón.** Una función en la nube con una base para la cola y archivos con vencimiento para los resultados. Valida, reparte y vence. No calcula.
3. **Servicio de cálculo.** Consulta cada 10 s, toma pedidos, calcula y devuelve. Late cada minuto con el estado de los datos.

## Ciclo de vida

- `queued → running → ready → vence` o `failed` con un motivo que la web sepa explicar: faltan datos, punto en tierra, demasiado largo, error interno.
- El reparto es atómico. Un pedido en curso sin novedades por 20 minutos vuelve a la cola y al tercer intento falla.
- Al arrancar, el servicio avisa que es su primera consulta y recupera enseguida lo que quedó a medias.
- El servicio termina cuando cambia su código y no tiene nada en marcha. Una línea de cron por minuto lo relanza; sin ella queda apagado.
- Los topes van en escalera: el del cálculo (15 min) es menor que el del proceso (18 min), y este menor que el plazo del buzón (20 min). Si no, el buzón reparte de nuevo algo que todavía se calcula.
- Los cálculos mueren con el servicio que los lanzó (`prctl` en Linux). Si no, al relanzarlo se duplican en un equipo compartido.
- Enviar dos veces el mismo pedido devuelve el mismo: la huella de un secreto generado en el navegador es la clave única.
- Se puede borrar con ese secreto. Si se borra mientras se calcula, el servidor descarta el resultado sin error.
- Quien administra puede listar y borrar cualquiera. Los nombres son públicos y alguien puede escribir algo inapropiado.

## Límites

| Límite | De dónde sale |
| --- | --- |
| Tamaño de un pedido | Tiempo y memoria del caso máximo, con dos a la vez, dentro del tope por proceso |
| Trayectorias en total | El caso máximo medido: puntos por derivadores no alcanza, porque varias corridas multiplican |
| Pedidos por día | Escrituras gratuitas del almacenamiento y horas de cálculo |
| Activos a la vez | Lugar en la lista y espacio. Deja al menos el doble de lo que la campaña usa en un día |
| Por visitante | Alto: todo un barco puede salir por la misma dirección |
| Horas a la vista | Lo que dura la decisión que ayuda a tomar. Se eligieron 48 h; revísalo con el uso real |

Comprueba los cupos en la misma sentencia que inserta el pedido: si primero cuentas y después insertas, dos envíos juntos pasan el límite. Borrar un pedido no devuelve cupo.

Los límites se muestran antes de enviar y explican cómo entrar: «El máximo es 400 derivadores en total: baja a 20 por punto».

## Pedidos cerrados con contraseña

- El navegador deriva una clave con PBKDF2-SHA-256 (310 000 vueltas y sal al azar) y envía solo esa clave y la sal. La contraseña no sale del equipo.
- El servidor de cálculo cifra cada parte con AES-256-GCM, con `id/parte` como dato asociado. El buzón borra la clave al terminar.
- La lista pública muestra nombre y estado, nunca puntos ni parámetros.
- Dilo claro: nadie puede recuperar la contraseña, y el nombre del pedido sí se ve.
- Esto protege de curiosos con el enlace. Quien administra el servidor puede ver los parámetros mientras calcula. Para datos reservados hace falta otra arquitectura.

## Seguridad del buzón

- CORS solo para el origen de la web. No es una barrera contra programas: la validación y los cupos lo son.
- Valida todo otra vez en el servidor, con tipos exactos, rangos y tamaño máximo leído del cuerpo real.
- La clave del servidor de cálculo se compara en tiempo constante. Las fichas públicas salen de una lista de campos permitidos.
- Guarda una huella diaria de la dirección de red en lugar de la dirección. Bórrala al día siguiente o cuando termina el pedido.
- Las consultas a la base van siempre con parámetros.

## Física compartida entre motores

Si se ofrecen dos motores para comparar:

- Los dos reciben **el mismo campo ya combinado**, la misma máscara de tierra y los mismos números al azar. La diferencia que queda es la forma de interpolar e integrar.
- Explica qué muestra la comparación: cuánto pesa el método, no cuánto se equivoca la simulación.
- El primer elemento de cada punto sale exactamente de ahí y sin azar. Los demás reparten la incertidumbre.
- La turbulencia sola deja la nube demasiado angosta. Suma un error de corriente correlacionado en el tiempo y di que es orientativo si no está calibrado.
- Una combinación sin respaldo en la literatura se bloquea (`no`) o se marca (`warn`), con el motivo en la interfaz.
- Las corridas hacia atrás invierten el signo, no el campo.

Trampas de los motores: pueden tragarse un error a mitad de corrida (cuenta los pasos que devolvieron), cambiar el orden de las partículas (usa un identificador propio), traer una velocidad máxima por defecto que recorta corrientes fuertes, o ignorar en silencio una opción mal escrita.

## Resultado en pantalla

- Los vencimientos se calculan con la hora del buzón: el reloj de un equipo a bordo puede estar corrido.
- La web pregunta cada 15 s si espera algo, cada 60 s con la lista abierta y nunca con la pestaña oculta.
- Primero el resumen, que pesa pocos KB: trayectorias centrales, estadísticas y advertencias. Las nubes completas se ofrecen con su peso.
- Vista completa o animada, color por días, velocidad, simulación o punto, y una ficha al tocar.
- CSV y NetCDF se arman en el equipo.
- «Usar de base para otro pedido» ahorra volver a escribir todo.

## Pruebas propias de este patrón

- Reglas: un archivo de casos que corren TypeScript, el buzón y Python.
- Buzón completo en local, con reloj propio para adelantar vencimientos.
- Cortes: matar el servicio a mitad de un cálculo, apagar el buzón 12 segundos, borrar un pedido en curso, arrancar dos servicios a la vez.
- Dos pedidos máximos juntos, midiendo memoria.
- El recorrido real contra la web publicada: pedir, esperar, abrir en otro equipo, descargar, borrar.
