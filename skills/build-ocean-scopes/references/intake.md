# Entender el encargo

## Qué extraer del pedido

| Tema | Qué necesitas saber | Si no lo dicen |
| --- | --- | --- |
| Uso | Quién la abre, desde qué equipo, para decidir qué | Investigadores y tripulación, teléfono y computadora portátil, para elegir un destino |
| Conexión | Velocidad, cortes, costo por MB | Satelital lento: diseña para 128 kbit/s y cortes de minutos |
| Región | Oeste, sur, este, norte exactos | Propón una caja y muéstrala en un mapa |
| Fechas | Inicio de la campaña y cuándo debe estar estable | Estable dos semanas antes. Si no hay dos semanas, recorta a lo mínimo, publica cuanto antes y di qué queda sin observar |
| Señal | Si la van a abrir sin red | Pregunta: decide si hace falta guardar la app en el equipo |
| Hora | Zona horaria de la campaña y confusiones anteriores | Hora de la campaña y UTC, siempre juntas |
| Variables | Producto, nivel, resolución, frecuencia, días hacia atrás y adelante | Las que responden la pregunta de la campaña, sin sumar capas «por si acaso» |
| Actualización | Cada cuánto cambian los datos en la fuente | Mídelo: la hora de publicación real suele diferir de la documentada |
| Cálculo | Dónde corre, con qué permisos, qué comparte | Servidor sin administrador y compartido |
| Presupuesto | Si hay dinero para nube, dominios o servicios | Cero: todo tiene que entrar en planes gratuitos |
| Público | Quién puede ver los datos y los resultados | Pregunta. Los datos inéditos y las posiciones de una campaña pueden ser sensibles |
| Identidad | Portafolio, colores, letra, logos permitidos | Toma la del sitio donde se va a enlazar |
| Idiomas | Lenguas y variedad | Español latinoamericano neutro e inglés |
| Crédito | Grupo, instituciones, herramientas y datos que hay que citar | Lista cada fuente con su enlace y su licencia |
| Mantenimiento | Quién lo mira y cada cuánto | Nadie: diseña para que opere sola |

Los pedidos llegan escritos de corrido, con enlaces, restricciones y deseos mezclados. Haz una lista numerada de requisitos y consérvala: al final se recorre punto por punto. Presta atención a las frases que descartan algo («no quiero que se instale», «no modifiques lo actual»), porque valen igual que las que piden.

## Preguntas que sí conviene hacer

Pregunta cuando la respuesta cambia lo que vas a construir:

- ¿Los resultados pueden ser públicos? ¿Y los nombres o puntos que escribe la gente?
- ¿Quién administra el servidor y qué permite? ¿Hay normas de uso?
- ¿Qué nombre llevará? Compruébalo antes en buscadores y en GitHub.
- ¿El sitio donde se va a enlazar se edita a mano o se genera desde otra fuente?
- ¿Hay alguien más, persona o agente, que publique en ese mismo repositorio?

Decide sin preguntar lo que es técnico: formato de archivos, librerías, horarios, estructura de carpetas, límites iniciales. Explica la decisión en una frase.

## El nombre

Se piensa primero en inglés y debe leerse bien en español. Evita marcas ajenas y nombres de herramientas de terceros: a esas se las agradece en los créditos, con enlace. Da de dos a cuatro opciones cortas, comprueba que estén libres y recomienda una. Cambiarlo después cuesta un repositorio, una dirección, enlaces externos, textos e imágenes.

## Lista para la persona

Entrega una sola lista con todo lo que solo ella puede hacer. Por cada punto: dónde entrar, qué copiar, qué permiso marcar y cómo sabrán ambos que quedó bien. Sigue con lo que no depende de eso. Ejemplo:

1. Si no tiene cuenta, crearla en <https://github.com/signup> con un correo que revise: ahí llegan los avisos. Que envíe solo su nombre de usuario.
2. Crear en <https://github.com/new> el repositorio público `mi-scope`, sin README ni licencia automática. Salió bien si aparece «Quick setup».
3. Pegar una llave pública en *Settings → Deploy keys* con permiso de escritura ([pasos](github.md)).
4. Abrir una cuenta gratuita en el servicio del buzón, si hay pedidos ([cuentas](accounts.md)).
5. Activar *Pages* desde la rama `gh-pages` después de la primera publicación.
6. Probar en su teléfono, fuera de la red de la institución.

## Criterio de terminado

Acuérdalo al principio y en términos que la persona pueda comprobar: «abro la dirección en el teléfono, veo la corriente de hoy, marco un punto y sé a cuántas millas está». Separa lo que se puede afirmar hoy (publicada y probada) de lo que necesita tiempo (varios días de corridas sin intervención).
