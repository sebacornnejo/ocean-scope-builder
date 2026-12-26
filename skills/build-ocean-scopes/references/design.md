# Estética y textos

## Principio

El mapa es el protagonista y los controles son instrumentos apoyados encima. La plataforma tiene que parecer hermana del sitio desde donde se abre. Antes de dibujar, abre ese sitio y anota: fondo, dos colores de marca, letra, esquinas, grosor de bordes, forma de los títulos y alguna firma visual.

## Referencias y distancia

Mira Windy, earth.nullschool.net y el visor de Copernicus Marine para entender qué hace legible un campo en movimiento. Toma los principios: partículas sobre color, leyenda siempre visible, tiempo abajo, valor bajo el cursor. Construye la identidad con la marca propia.

## Ejemplo de sistema

| Elemento | Regla de las plataformas Scope |
| --- | --- |
| Fondo | Negro. A bordo cansa menos de noche y hace resaltar el dato |
| Violeta `#5700ff` | Títulos de panel y bordes |
| Lima `#a8ff00` | Lo que se puede tocar. En bloque con texto negro, lo que está activo |
| Letra | Fira Code en 400 y 700, cifras tabulares |
| Forma | Esquinas rectas, bloques planos, borde de 1 px, `>_` como firma |
| Números | Grandes, con la unidad más pequeña al lado |
| Movimiento | De 120 a 250 ms, solo `transform` y `opacity`. Fundido entre campos |

Para otra marca, también una de fondo claro, cambian los valores y se conserva la disciplina: un color para actuar, uno para estructurar, el resto neutro. Los datos se quedan con el color.

**Evita** lo que delata una plantilla: degradados decorativos, vidrio esmerilado, sombras difusas, tarjetas muy redondeadas, íconos genéricos en círculos, emojis, títulos gigantes vacíos y textos de venta.

## Paletas

- Secuencial perceptual para magnitudes, divergente con centro neutro para lo que tiene signo, categórica validada para identidades. Las de cmocean son un buen punto de partida.
- Interpola en OKLab. Comprueba que se lea con daltonismo y en escala de grises.
- Cada capa conserva su rango entre días, para poder comparar.
- Las partículas llevan un núcleo claro y un borde oscuro tenue: se leen sobre cualquier fondo.
- Con trayectorias en pantalla, baja la intensidad de las partículas.
- La leyenda tiene de 3 a 6 marcas en números redondos de la unidad elegida.

## Pantallas

Diseña y revisa en cuatro tamaños: 1366 × 800, 1024 × 600, 390 × 844 y 360 × 640. En cada uno comprueba que nada se desborde, que la región se vea con un panel abierto y que los botones se alcancen con el pulgar.

Mira las capturas, no solo la prueba automática. Busca textos cortados, etiquetas superpuestas, huecos entre costa y campo, bandas de color y controles tapados. En la animación comprueba que las etiquetas de tiempo no se pisen.

## Textos

- Frases cortas y normales. El botón dice lo que hace: «Descargar», «Agregar», «Ver ficha».
- Español latinoamericano neutro: tú, «aquí», «descargar», «activa», «computadora» o «equipo», «teléfono». Sin voseo ni regionalismos, salvo pedido expreso. Revisa todo el diccionario, los metadatos, los errores y lo que aparece al compartir.
- El inglés se escribe como inglés, no como traducción literal.
- Un error dice qué pasó, qué se conserva y qué hacer: «No se pudo enviar. El pedido está guardado y se reintenta solo cuando vuelva la conexión».
- Un aviso dice qué fuente, desde cuándo y qué se está mostrando.
- Los términos técnicos aparecen con su explicación al lado. Conserva las palabras del oficio que usa la persona, como «lance».
- Fechas y horas: UTC y la hora de la campaña, juntas, cada una con su día y su nombre. La hora del equipo puede estar mal puesta: no la uses sin decirlo.

## Entrada en un portafolio

Usa las clases que ya existen allí. Una miniatura liviana (webp, unos 20 KB, con ancho y alto declarados), el nombre y una frase. La ficha enlaza a la plataforma y la plataforma enlaza de vuelta.

## Créditos

Sección propia con tres partes: datos, herramientas y personas. Cada nombre enlaza a su sitio. Aclara que el proyecto es independiente y que los errores son propios. Usa un logo solo con permiso y archivo oficial. Si no lo hay, el nombre en texto alcanza.
