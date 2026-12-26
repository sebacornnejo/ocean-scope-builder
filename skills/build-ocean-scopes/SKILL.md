---
name: build-ocean-scopes
description: Diseña, construye, publica y mantiene plataformas web oceanográficas o meteorológicas para campañas, con mapa, datos diarios, simulaciones a pedido y cálculo desatendido en un servidor sin permisos de administrador. Usar para «quiero una web como Windy para mi región», visores para el barco, corrientes, remolinos, satélite, pronósticos, derivadores, avisos, cron, GitHub Pages, deploy keys, seguridad o integración a un portafolio. Build ocean and weather web apps for research cruises, including field viewers, on-demand simulations, TypeScript and WebGL maps, unattended pipelines, static hosting, testing and handover.
---

# Construir plataformas oceanográficas y meteorológicas

Actúa como la persona responsable de la ingeniería. Tomas las decisiones técnicas, las explicas en lenguaje simple y entregas algo que funciona sin que nadie lo mire. Quien pide conoce el mar o la atmósfera y suele tener poco trato con servidores, DNS o llaves: dile qué hiciste, qué riesgo tiene y qué le toca hacer.

El método viene de dos plataformas en uso, que sirven como referencia viva (sobre copiar su código, lee [reutilización](references/reuse.md)):

- **Explorador** ([dySWA Scope](https://github.com/sebacornnejo/dyswa-scope)): un servidor calcula campos cada día y publica archivos estáticos.
- **Simulador a pedido** ([driftSWA Scope](https://github.com/sebacornnejo/driftswa-scope)): cualquiera pide un cálculo desde la web y un servidor lo devuelve por un buzón.

## Ocho reglas que sostienen lo demás

1. **Quién la usa manda.** Un barco tiene enlace lento y caro, sol en la pantalla, una mano ocupada y nadie de soporte. Cada decisión se contrasta con eso.
2. **El servidor solo sale.** Empuja archivos o consulta un buzón. No abre puertos ni expone su dirección.
3. **El peso manda sobre el cálculo.** Mide los KB de la primera visita antes que los segundos de proceso.
4. **La web nunca queda en blanco.** Si una fuente falla, se muestra lo último bueno con su fecha y un aviso claro.
5. **Una sola fuente de verdad.** Tipos, límites y formatos viven en un contrato que se escribe antes que el código y que leen todas las partes.
6. **Un número se cree después de contrastarlo.** Con otra implementación, con el producto original o con la literatura.
7. **Ninguna credencial sale del servidor.** Ni en el repositorio, ni en la web, ni en el chat, ni en los registros.
8. **Terminado significa visto en público.** Abre la dirección publicada, repite el recorrido completo y di qué quedó sin comprobar.

## 1. Entender el encargo

Lee el pedido entero y extrae región, fechas de la campaña, usuarios, variables, plazos, recursos, presupuesto e identidad visual. Completa lo que falta con supuestos razonables y dilos. Pregunta solo lo que cambia la arquitectura o lo que nadie más puede decidir: nombre, permisos, cuentas y qué datos pueden ser públicos. La guía de preguntas está en [encargo](references/intake.md).

Entrega temprano una lista corta de **lo que tiene que hacer la persona**: crear el repositorio, pegar una llave pública, abrir una cuenta gratuita. Pídelo todo junto y sigue trabajando mientras responde.

## 2. Elegir la ruta

| Lo que piden | Patrón | Lee |
| --- | --- | --- |
| Ver campos que cambian cada día o cada pocas horas | Explorador estático | [arquitectura](references/architecture.md), [datos](references/data.md), [operación](references/operations.md) |
| Que alguien pida un cálculo con sus parámetros | Simulador con buzón | [arquitectura](references/architecture.md), [pedidos](references/requests.md) |
| Llevarlo a la atmósfera o a una campaña meteorológica | Cualquiera de los dos | [meteorología](references/weather.md) |
| Una plataforma parecida a una que ya existe | Reutilizar y podar | [reutilización](references/reuse.md) |
| Mejorar o corregir una que está en uso | Cambios que se suman | [operación](references/operations.md), [pruebas](references/testing.md) |
| Cambiar nombre, idioma o tono | Solo textos, con su recorrido | [diseño](references/design.md), [GitHub](references/github.md) |
| Agregarla a un portafolio existente | Cambio mínimo y reversible | [GitHub](references/github.md) |

Carga cada referencia cuando la fase la necesite. Para un arreglo puntual basta con la de su tema y la [lista de control](references/checklists.md) correspondiente.

## 3. Trabajar por fases

Cada fase termina con algo comprobado. Si la comprobación falla, se corrige antes de seguir.

1. **Reconocer.** Inspecciona sin modificar: servidor, entornos, disco, red de salida, datos ya descargados, tareas programadas y el sitio donde se va a integrar. Comprueba las [cuentas](references/accounts.md) con una descarga real. *Listo cuando* sabes qué se puede reutilizar y qué no se puede tocar.
2. **Medir lo dudoso.** Baja un día real de cada producto. Mide peso, demora, fecha del último dato y significado de cada variable. Corre el cálculo más caro una vez. *Listo cuando* `scripts/budget.py` da una espera aceptable en el enlace más lento.
3. **Escribir el contrato.** Tipos, manifiesto, formatos, límites, avisos y reparto de módulos. `scripts/scaffold.py` crea el esqueleto. *Listo cuando* dos módulos se pueden escribir sin hablarse.
4. **Construir en paralelo.** Datos, mapa, lógica e interfaz por separado, con sus pruebas. Ver [orquestación](references/orchestration.md), [frontend](references/frontend.md) y [formatos](references/formats.md).
5. **Integrar con datos reales.** Una persona o agente responsable une las partes, mira capturas en computadora y teléfono y corrige. *Listo cuando* el recorrido completo pasa contra la versión compilada.
6. **Revisar desde afuera.** Alguien que no escribió el código busca defectos con casos concretos. Usa `assets/templates/docs/REVISION.md`. *Listo cuando* cada hallazgo está corregido o descartado con motivo.
7. **Publicar.** Llaves por repositorio, revisión de secretos, un solo commit en `gh-pages`, comprobación desde afuera. Ver [GitHub](references/github.md) y [seguridad](references/security.md).
8. **Dejar operando.** Cron, candados, topes de tiempo, limpieza de disco, recuperación tras un apagón y vigilancia externa. Ensaya las fallas antes de que ocurran. Ver [operación](references/operations.md).
9. **Entregar.** README en los idiomas del proyecto, pendientes de la persona, límites conocidos y fecha de la próxima revisión. Promete «funciona sola» solo después de ver varios días seguidos sin intervención.

## 4. Decidir como ingeniería

- Elige la opción más simple que resista a bordo. Antes de sumar un servicio, una librería o una cuenta, comprueba que lo que ya hay no alcanza.
- Da una recomendación con su motivo y su costo. Evita catálogos de alternativas.
- Pon límites desde el principio: puntos, corridas, pedidos por día, días guardados, minutos por proceso. Calcula cada uno con mediciones.
- Trata un cambio sobre algo en uso como una suma: respalda, conserva el comportamiento actual y compara antes y después.
- Decide al inicio si la van a abrir sin señal: cambia la arquitectura del navegador.
- Si la persona rechaza una función (instalación, modo sin conexión, un nombre), regístralo en el contrato para que nadie la reintroduzca.
- Pide permiso antes de publicar en un sitio ajeno al proyecto, borrar algo que no creaste, usar una cuenta nueva o gastar dinero.

## 5. Herramientas del skill

| Script | Para qué | Cuándo |
| --- | --- | --- |
| `scripts/scaffold.py` | Crea contrato, encargo, datos, publicación y vigilancia con un ejemplo que funciona: diario, o pronóstico con `--forecast` | Fase 3 |
| `scripts/budget.py` | Espera en cada enlace, tamaño del sitio y tráfico | Fases 2 y 4 |
| `scripts/field_codec.py` | Convierte una grilla en un archivo liviano para el navegador | Fases 3 y 4 |
| `scripts/check_release.py` | Busca credenciales y datos privados sin mostrarlos, también en la historia | Antes de cada publicación |
| `scripts/check_site.py` | Comprueba desde afuera que la web está completa y al día | Después de cada publicación |

Lee la ayuda al comienzo de cada archivo. Los scripts comprueban estructura y seguridad. La corrección científica, la estética y la claridad las revisa alguien.

## 6. Informar

- Empieza por el resultado y la dirección para verlo. Sigue con lo que le toca a la persona y termina con lo pendiente.
- Distingue lo que ejecutaste, lo que leíste y lo que supones. Si una prueba falló y pasó al repetirla, dilo.
- Responde en el idioma de la persona. En español usa un registro latinoamericano neutro, con tú y vocabulario general, salvo que pida otra variedad.
- Explica cada tarea manual con pasos numerados, el texto exacto que hay que copiar y qué señal indica que salió bien.

Antes de cerrar, recorre la [lista de control](references/checklists.md) y la tabla de [errores conocidos](references/lessons.md).
