# Pruebas y verificación

Una prueba vale por el error que podría encontrar. Escribe primero las que evitan una decisión equivocada en el mar.

## Capas de prueba

| Capa | Qué comprueba | Con qué |
| --- | --- | --- |
| Unidades | Geodesia, unidades, lectura de coordenadas, formatos, reglas | `vitest`, `unittest` |
| Contrato | Los mismos casos en TypeScript y en Python; un archivo escrito en un lado y leído en el otro | Un JSON de casos y archivos pequeños de muestra |
| Ciencia | Campo contra el original, integración contra otra implementación | Script aparte, con tolerancias escritas |
| Integración | Descargar, calcular, armar el manifiesto y publicar en un repositorio local | `tests/` de este skill muestra cómo |
| Fallas | Fuente caída, archivo cortado, proceso muerto, sin red, disco sin lugar | Copia del proyecto, nunca el que está en uso |
| Recorrido | Lo que hace una persona, contra la versión compilada y contra la publicada | Playwright |
| Visual | Capturas en cuatro tamaños y dos idiomas | Alguien que las mire |

## Casos que no pueden faltar

**Navegación**
- Rumbo en los cuatro cuadrantes, cerca del polo de la región y en el antimeridiano si aplica.
- Distancia contra un valor publicado. La distancia escrita, el rumbo y la línea del mapa usan la misma definición.
- `54°48,5'S`, `-54.808`, `54 48 30 S`, coma y punto, `O` y `W`, texto con espacios de más.
- Coordenadas sin hemisferio, invertidas y fuera de la región.

**Datos**
- Norte arriba con un campo asimétrico. Máscara igual a la original.
- Falta un día, falta una capa entera, manifiesto vacío, un solo día.
- Fin de año, 29 de febrero y medianoche UTC con el equipo en otra zona horaria.

**Red**
- Lenta (128 kbit/s), cortada a mitad de un archivo, sin red al abrir, 404 por una publicación nueva, HTML de un portal cautivo con código 200.
- Un archivo que tarda minutos pero avanza no se cancela.

**Equipo**
- Permiso de posición negado, precisión de 3 km, posición de hace 10 minutos.
- Sin WebGL2, contexto perdido, `localStorage` bloqueado, movimiento reducido.
- Teclado solo. Pantalla de 360 × 640 con el texto más largo.

**Operación**
- Dos corridas a la vez, apagón a mitad de una escritura, diez días sin red, índice vacío.

## Recorrido automatizado

- Corre contra `vite preview` con la misma ruta y la misma política de seguridad de la publicada, y después contra la dirección real.
- Divide en grupos independientes para correr en paralelo sin saturar el servidor compartido. Cada grupo usa su puerto y un nombre único para los datos que crea.
- Falla ante cualquier error de consola, pedido a otro dominio o respuesta 4xx inesperada.
- Mide bytes de la primera visita, tiempo hasta ver el mapa, cuadros por segundo y memoria tras 20 cambios.
- En un servidor sin pantalla, WebGL2 corre por software. Sirve para comprobar que dibuja bien, no para medir velocidad. Con Chromium: `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
- Comprueba valores, no solo que un elemento exista: lee el número bajo un punto conocido y compáralo con el original.

## Mirar

Abre cada captura. Pregunta: ¿se entiende en tres segundos qué estoy viendo, de qué día y en qué unidad? Busca etiquetas encimadas, textos cortados, contraste bajo, huecos y desfases. Una prueba en verde con una pantalla fea sigue pendiente.

## Después de publicar

1. `scripts/check_site.py URL --all --build web/dist`.
2. Recorrido completo contra la dirección pública, en computadora y teléfono.
3. Entrada desde el portafolio, haciendo clic.
4. Páginas ajenas sin cambios, comparadas por huella.
5. Prueba de la persona en su propio teléfono, fuera de la institución.

## Informar resultados

Escribe números y comando: «104 pruebas unitarias pasan; recorrido de 287 comprobaciones, 0 fallas». Agrega lo que quedó sin comprobar: por ejemplo, fluidez en un teléfono real o lector de pantalla. Si algo falló una vez y pasó después, explica la causa o déjalo como pendiente.
