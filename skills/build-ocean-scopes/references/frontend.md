# Frontend: TypeScript, HTML, CSS y WebGL

## Base

- TypeScript estricto, Vite, MapLibre GL para la cámara, capas WebGL2 propias, `fflate` y `vitest`. Pocas dependencias y versiones fijas en `package-lock.json`.
- `base: './'` en Vite: la app vive en una subcarpeta y también abre en local.
- El mapa va en su propio trozo de código. Al cambiar un texto, quien vuelve no baja otra vez 280 KB.
- Letra propia recortada a los caracteres usados (unos 23 KB por peso), con `preload` y `font-display: swap`.
- El navegador no habla con nadie más. La política de seguridad de contenido lo impone y, si hay buzón, lo agrega como único destino.

```html
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; worker-src 'self' blob:; child-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'" />
```

Comprueba la política con la versión compilada. En desarrollo Vite necesita permisos que la publicada no debe tener.

## Módulos y responsabilidades

| Carpeta | Contiene | No contiene |
| --- | --- | --- |
| `map/` | Cámara, campo de color, partículas, líneas, marcadores, etiquetas | Textos de paneles, red |
| `ui/` | Paneles, estado, avisos | Cuentas geodésicas, WebGL |
| `nav/` | Geodesia, unidades, lectura de coordenadas | Acceso al DOM |
| `data/` | Descarga, decodificación, caché | Interfaz |
| `i18n/` | Un diccionario por idioma, con el mismo tipo | Lógica |
| `config/` | Capas, paletas, fuentes, límites | Funciones |

Un diccionario tipado (`export type Dict = typeof es`) convierte una traducción faltante en error de compilación. Los textos con números son funciones, para resolver plurales.

## Red de barco

Lo que separa una web de tierra de una que sirve a bordo:

- **Corta por falta de avance, no por demora.** Un archivo que llega a 5 KB/s está bien. Uno que no recibe un byte en 20 s se reintenta. El tiempo límite tiene que cubrir también la lectura del cuerpo, no solo las cabeceras. `assets/templates/web/src/net.ts` lo resuelve.
- Lo descargado se conserva entre visitas en Cache Storage, si se decodificó bien. Sin ese almacenamiento la app funciona igual.
- Un archivo que agotó sus intentos no se vuelve a pedir en cada redibujo: solo con «Reintentar» o al volver la conexión.
- Tres intentos con espera creciente. Un 404 no se reintenta igual: se relee el manifiesto.
- Muestra el esqueleto y el mapa base enseguida y los campos después.
- Baja de entrada solo lo liviano. Lo pesado se ofrece con su peso: «Descargar temperatura · 60 KB».
- La reproducción anuncia cuánto falta bajar antes de empezar.
- Un contador discreto muestra lo descargado en la sesión.
- Al volver la conexión reintenta solo lo que falló. Al volver a la pestaña después de 10 minutos, relee el manifiesto.
- **Sin señal.** Si van a abrirla donde no hay red, guarda la app y los últimos datos con un service worker, muestra la hora del dato y avisa su edad. Acuérdalo en el encargo: hay quien no lo quiere, y un service worker mal versionado deja a la gente en una app vieja.
- Un portal cautivo devuelve HTML con código 200: valida la respuesta antes de usarla.
- Los envíos llevan un identificador generado en el equipo. Repetir el mismo pedido no lo duplica.

## Estado

- Un objeto de estado y una función que redibuja lo que cambió. La animación no pasa por ahí: solo toca el mapa, el reloj y el cursor.
- Capa, día, centro y ruta van en el fragmento de la dirección. Un enlace a un día que ya no está avisa y muestra otro.
- Preferencias y borradores en `localStorage`, con `try/catch`: en modo privado puede fallar.
- Al redibujar, conserva lo que la persona está escribiendo y el foco del teclado.
- **Nunca muestres datos de un día con la fecha de otro.** Mientras baja el nuevo, marca sobre el mapa qué se está viendo. Si falla, quita el campo.

## Mapa y WebGL2

- Campo como textura de 8 bits, decodificado y coloreado en el fragment shader con una paleta de 256 × 1 interpolada en OKLab. La interpolación ignora celdas sin dato y corta limpio en la costa.
- Mercator en latitud: malla subdividida o conversión por píxel. Con dos triángulos el campo se desfasa.
- Envía a la GPU coordenadas relativas al centro de la región: en 32 bits, las absolutas tiemblan al acercar.
- Orden de dibujo: campo, tierra, isobatas, partículas y trayectorias, marcadores, etiquetas.
- **Partículas** como estelas geográficas: cada una guarda su historial en coordenadas del mapa y se dibuja como cinta. Al mover o ampliar quedan pegadas al agua, sin borrones. `lineWidth` mayor que 1 no existe en WebGL2: las líneas son cuadriláteros.
- Velocidad visual parecida en todos los zooms, menos partículas en pantallas pequeñas y menos si el cuadro tarda más de 20 ms sostenidos.
- **Trayectorias** en texturas de posiciones, con geometría que el vértice deduce de su número. Cambiar color, reloj o visibilidad solo cambia uniforms: 480 000 posiciones sin volver a subir nada.
- Sin movimiento no hay repintado. Pausa con la pestaña oculta. Con `prefers-reduced-motion` las estelas quedan quietas.
- Recrea los recursos después de `webglcontextrestored`. Sin WebGL2, la app avisa y siguen funcionando las tablas, la ruta y las coordenadas escritas.
- Marcadores en el DOM, para poder tocarlos, enfocarlos y leerlos. Área táctil de 44 px aunque el dibujo sea menor.
- El encuadre descuenta los paneles abiertos. En un teléfono, con una hoja abierta, la región tiene que verse en la franja libre.

## Posición y navegación

- Geolocalización solo cuando la persona toca el botón. Seguimiento continuo solo si lo activa. Arrastrar el mapa pausa el seguimiento sin apagar el GPS.
- Muestra antigüedad después de 2 minutos, marca «posición vieja» después de 5 y «aproximada» si la precisión supera 1 km. En ese caso no muestres milésimas de minuto.
- Ofrece siempre escribir coordenadas a mano. Acepta grados decimales, grados y minutos, y grados, minutos y segundos; coma o punto; O y W.
- Sin hemisferio, interpreta solo si el resultado cae en la región, y muestra cómo se interpretó.
- Rumbo constante (loxodrómica) para el timón, con su distancia y su línea recta en Mercator. No mezcles rumbo loxodrómico con distancia de círculo máximo.
- La corriente «va hacia» y el viento «viene de». Escríbelo.
- El tiempo de navegación aclara que supone velocidad constante, sin corriente ni viento.
- La posición no sale del equipo. Si una ruta compartida la incluye, avísalo y ofrece quitarla.

## HTML y accesibilidad

- `lang` y título cambian con el idioma. Un solo `h1`. Regiones con nombre, `aria-live` para avisos y botones que son `button`.
- Todo se puede hacer con teclado. `Esc` cierra, las flechas mueven el tiempo y el foco vuelve a donde estaba.
- Contraste mínimo 4,5:1. El color nunca es la única señal: forma, trazo o texto lo acompañan.
- Metadatos para compartir: título, descripción, imagen de 1200 px y dirección absoluta.
- `noscript` con un mensaje en los idiomas del sitio.

## CSS

- Variables para color, espacio y zonas seguras del teléfono (`env(safe-area-inset-*)`, con `viewport-fit=cover`).
- Computadora: mapa completo con paneles al costado. Teléfono: barra inferior y hojas que dejan el mapa a la vista.
- Campos de texto de 16 px: con menos, iOS amplía la página.
- `overflow-wrap`, mínimos en cero dentro de flex y pruebas con el texto más largo de los dos idiomas.
- Cifras tabulares para que los números no bailen al animar.
