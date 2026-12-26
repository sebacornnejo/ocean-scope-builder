# Orquestar el trabajo

Sirve para un equipo de personas, para varios agentes o para una sola persona que avanza por módulos.

## Cuándo repartir

Reparte cuando las partes son grandes, independientes y tienen un contrato cerrado. Un arreglo de pocas líneas, una integración o un cambio de textos se hace mejor en una sola mano. Cada encargo cuesta: hay que escribirlo, esperar, leer el resultado y comprobarlo.

## Quién hace qué

| Papel | Tareas | Qué necesita |
| --- | --- | --- |
| Responsable | Pedido, decisiones, contrato, datos reales, integración, publicación, conversación con la persona | El contexto completo |
| Mapa y visualización | WebGL, cámara, partículas, marcadores | El mejor criterio visual y técnico disponible |
| Interfaz | Paneles, textos, estados, teléfono | Criterio de diseño y paciencia con los detalles |
| Lógica | Geodesia, unidades, formatos, reglas, exportación | Firmas exactas y casos de prueba |
| Cálculo | Descarga, diagnósticos, motores | Conocer la física y los productos |
| Literatura | Coeficientes, errores típicos, citas | Acceso a artículos y orden de no inventar |
| Revisión | Buscar defectos sin haber escrito el código | Solo lectura y permiso para desconfiar |

La persona responsable se queda con lo que cruza módulos: datos de verdad, publicación y secretos. No se delegan credenciales.

Con agentes de distinta capacidad, asigna los más capaces al mapa, la interfaz, la física y la revisión; los rápidos, a la lógica con firma cerrada. Dos o tres a la vez alcanzan. Más procesos compiten por el servidor y más informes sin leer no suman.

## Un buen encargo

1. **Objetivo** en una frase y para quién es.
2. **Qué leer antes:** contrato, `docs/BRIEF.md` y los archivos que sirven de ejemplo.
3. **Archivos propios**, y prohibición de tocar los demás.
4. **Firma exacta** de lo que entrega.
5. **Datos de muestra reales** y dónde están.
6. **Comprobaciones** que tiene que ejecutar y tolerancias.
7. **Recursos:** puerto propio, procesos a la vez, tiempo máximo.
8. **Qué no hacer:** publicar, hacer commits, leer credenciales, agregar dependencias, cambiar el contrato.
9. **Informe:** qué quedó, qué comprobó y con qué resultado, qué no comprobó, qué no cierra.

La plantilla `assets/templates/docs/BRIEF.md` reúne lo común para no repetirlo.

## Orden que funcionó

```
contrato + datos reales de muestra
   ├─ mapa ───────────────┐
   ├─ lógica con pruebas ──┼─▶ interfaz ──▶ integración ──▶ revisión externa ──▶ correcciones
   └─ datos y cálculo ─────┘                                                        │
                                        ensayo de fallas ◀── publicación de prueba ◀─┘
                                               └─▶ publicación ─▶ verificación pública ─▶ portafolio
```

La interfaz empieza con un doble del mapa y datos de muestra, y cambia al real cuando está. El responsable avanza con la operación y la publicación mientras tanto.

## Mientras otros trabajan

- No repitas lo que delegaste. Avanza en otra parte o espera.
- Si el contrato cambia, avisa a todos los afectados el mismo día, con el motivo y lo que tienen que ajustar.
- Un trabajo cortado a la mitad se retoma con su contexto y con la lista de lo que cambió desde entonces, no desde cero.
- Anota decisiones, resultados de mediciones y rechazos de la persona en un archivo interno. Una conversación larga se pierde; el archivo queda.

## Recibir un módulo

1. Lee el informe y desconfía de lo que afirma sin mostrar cómo lo comprobó.
2. Ejecuta sus pruebas tú.
3. Abre el resultado con datos reales y míralo.
4. Busca lo que no estaba en el encargo: dependencias nuevas, archivos ajenos, puertos abiertos, procesos sin cerrar.
5. Comprueba que las firmas coincidan con el contrato.

## Revisión independiente

Encárgala a quien no participó y no le adelantes tu conclusión. Dale la plantilla `REVISION.md`, solo lectura y un orden de prioridades: operación, corrección científica, robustez, privacidad. Pide casos concretos y distingue lo ejecutado de lo leído.

Para cada hallazgo: reprodúcelo, corrige la causa, agrega una prueba y busca el mismo defecto en otros lugares. En las plataformas de origen, la revisión encontró 15 problemas que las pruebas no veían, entre ellos rumbos que no correspondían a la línea dibujada y un índice que quedaba vacío tras un corte de luz.

## Conversar con la persona

- Anuncia lo que harás en una o dos frases y muestra avances que pueda abrir.
- Junta las preguntas. Mientras responde, sigue con lo que no depende de ella.
- Una corrección suya vale para todo el proyecto: si rechaza una variedad de español en un botón, revisa todas las pantallas, los README y los mensajes.
- Si pregunta «¿es seguro?», responde sí o no primero.
- Al cerrar, separa «hecho y comprobado», «te toca a ti» y «queda en observación».
