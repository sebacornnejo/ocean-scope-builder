# Contrato y formatos

El contrato se escribe primero. Tiene dos archivos: `web/src/contract.ts`, con los tipos, y `docs/CONTRATO.md`, con lo que los tipos no dicen. Las plantillas están en `assets/templates/`.

## Qué tiene que fijar

- Forma del manifiesto, de cada archivo de datos y de cada aviso.
- Unidades base, convención de tiempo, orden de filas y significado de «sin dato».
- La interfaz `MapView`: lo único que la interfaz de usuario sabe del mapa. Permite probar cada lado con un doble.
- Los límites, si hay pedidos, en `reglas.json`. Lo leen TypeScript, el buzón y Python, y una prueba comprueba que no haya copias distintas.
- Lo que la persona descartó.

Un campo nuevo se agrega primero al contrato y después se avisa a cada módulo, con el motivo.

## Manifiesto

Un JSON pequeño que nombra todo lo publicado:

```json
{"v": 1, "generated": "2026-12-26T15:32:24Z", "region": [-71, -59, -42, -32.8], "days": ["2026-12-25", "2026-12-26"],
 "layers": {"cur": {"2026-12-26": {"f": "20261226/cur.1f3a9c02be.bin", "b": 37120}}}, "notices": []}
```

- `b` permite mostrar el peso antes de bajar y detectar archivos cortados.
- Los días navegables siguen a la capa principal. Si esa fuente se detiene, siguen a la más actualizada: lo viejo de una no esconde lo nuevo de otra.
- El manifiesto se relee con `cache: 'no-cache'`. Los demás archivos nunca cambian de contenido: la app los guarda en Cache Storage después de decodificarlos bien, descarta una copia dañada y borra los que el manifiesto ya no nombra. El caché propio del navegador no alcanza, porque Pages lo limita a 10 minutos.
- Publica también los archivos del manifiesto anterior: una página abierta los sigue pidiendo.
- Un 404 significa que hubo una publicación nueva: se relee el manifiesto una vez y se pide el nombre nuevo.

## Campo de color

`scripts/field_codec.py` y `assets/templates/web/src/codec.ts` son las dos mitades del mismo formato.

```
gzip( uint32 largo de cabecera | cabecera JSON | bandas uint8 )
```

- 255 niveles alcanzan para colorear y para leer un valor a bordo. Fija el rango físico cuando los días se comparan entre sí; en corrientes usa uno simétrico que contenga todo el campo (`symmetric`), porque un tope recorta justo los valores fuertes y uno asimétrico corre el cero. El codificador avisa si algo quedó fuera.
- La diferencia horizontal antes de comprimir reduce el peso a la mitad o menos en campos suaves.
- Escala logarítmica para clorofila y `ln(1+v/20)` para profundidad.
- `mtime=0` al comprimir: el mismo contenido produce la misma huella y no se vuelve a publicar.
- GitHub Pages entrega `.bin` sin descomprimir: la app lo hace, por ejemplo con `fflate`.
- Corrientes en dos bandas, `u` y `v`. El módulo se calcula al dibujar.

Pruebas mínimas: ida y vuelta, máscara idéntica, fila 0 al norte con un campo asimétrico, grilla irregular rechazada y un archivo generado en Python leído en TypeScript.

## Trayectorias

- Posiciones enteras en diezmilésimas de grado. Se guarda la salida y después la diferencia de la diferencia: en un movimiento suave casi todo queda cerca de cero.
- Los bytes bajos y los altos se guardan por separado. Comprime mucho mejor que alternarlos.
- Por derivador: último instante válido y motivo del final (llegó, varó, salió de la región). Después de ese instante no se dibuja.
- Paso de salida según el plazo: cada hora hasta 5 días, cada 3 horas después.
- Tres partes: un resumen de pocos KB que alcanza para ver el resultado, las trayectorias completas y la corriente media. Las dos últimas se bajan a pedido.

## Mapa base

Costa e isobatas en milésimas de grado como diferencias enteras. Costa simplificada e isobatas en unos 66 KB comprimidos para una región de 30° por 26°. Calcula las isobatas con la batimetría completa y simplifica después: con una grilla gruesa la frontera se corre.

## Exportar

- CSV en UTF-8, una fila por posición, con unidades en el encabezado, y NetCDF con convención CF (`featureType: trajectory` para trayectorias).
- Se arman en el navegador con lo que ya se bajó. A bordo, pedir otra vez lo mismo cuesta dinero.
- Incluyen fuente, fecha del dato, parámetros y versión. Comprueba el NetCDF abriéndolo con otra biblioteca.
- Rutas en GPX y enlace compartible en el fragmento de la dirección.
