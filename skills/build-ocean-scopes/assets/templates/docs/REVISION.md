# Encargo de revisión independiente

Lee `README.md`, `docs/BRIEF.md` y `docs/CONTRATO.md`. Solo lectura: no edites, no publiques, no toques cron ni leas archivos de credenciales.
Si necesitas probar algo, copia lo mínimo a una carpeta temporal nueva.

Busca defectos reales, con un caso concreto en que algo salga mal, en este orden:

1. **Operación desatendida.** Web congelada, vacía o con datos incorrectos sin aviso. Candados tomados, disco que crece, manifiesto que nombra archivos que
   no se publican, poda que borra algo en uso, descargas truncadas, cambio de año, 29 de febrero, medianoche UTC frente a hora local, procesos colgados.
2. **Corrección científica y de navegación.** Signos, orden norte-sur, unidades, rumbos, distancias, tiempos, coordenadas escritas a mano, interpolación junto a
   la costa, componentes sumadas dos veces, significado de cada texto frente a lo que calcula el código.
3. **Robustez de la web.** Falta una capa o un día, el manifiesto cambia con la página abierta, enlaces viejos, pérdida de señal a mitad de una descarga,
   GPS impreciso o detenido, teléfono en vertical.
4. **Privacidad.** Rutas, correos, claves o la posición de la persona que salgan sin aviso.

Informe: hasta 15 hallazgos por gravedad, cada uno con archivo y línea, caso, consecuencia y arreglo en dos líneas. Marca cuáles comprobaste ejecutando y cuáles
son por lectura. No informes cuestiones de estilo. Si algo importante está bien, dilo en una línea.
