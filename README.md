# Ocean Scope Builder

[Español](#espanol) · [English](#english) · [Plataformas de origen](#plataformas-de-origen) · [Source platforms](#source-platforms)

<a id="espanol"></a>

# Construir plataformas oceanográficas y meteorológicas

<img src="skills/build-ocean-scopes/assets/icon.png" width="112" alt="Mira circular con líneas de corriente y dos remolinos" />

**by Anarcomedia** · Versión 1.0.0

Skill para diseñar, construir, publicar y mantener plataformas web que acompañan campañas en el mar o en la atmósfera. Reúne el método con que se hicieron dos plataformas en uso: qué preguntar, qué medir, cómo decidir, cómo repartir el trabajo, qué revisar y cómo dejar todo operando sin que nadie lo mire.

Sirve para un visor de corrientes que se actualiza solo, para un simulador que recibe pedidos desde el barco o para llevar la misma idea a pronósticos, radiosondeos y tormentas. Parte de recursos modestos: un servidor sin permisos de administrador, planes gratuitos y una conexión satelital lenta.

## Empezar

1. Copia [`skills/build-ocean-scopes/`](skills/build-ocean-scopes/) a la carpeta de skills de tu agente. Mantén juntos el archivo principal, las referencias, las plantillas y los scripts.
2. Pídele al agente que use `build-ocean-scopes` y cuéntale la región, las fechas de la campaña, quién va a mirar la web y qué necesita decidir con ella.
3. Recibirás una propuesta con su motivo y una lista corta de lo que solo tú puedes hacer, como crear el repositorio y pegar una llave pública. El resto avanza mientras tanto.

| Quiero… | Ejemplo |
| --- | --- |
| Un visor para mi campaña | «Zarpamos en marzo entre 20°S y 30°S. Quiero ver corrientes, temperatura y dónde está el barco, desde el teléfono y con poca señal.» |
| Un simulador que responda pedidos | «Que cualquiera a bordo marque un punto y una hora, y reciba hacia dónde va un derivador en cinco días.» |
| Llevarlo a la meteorología | «Haremos radiosondeos en enero. Necesito viento en altura por hora de validez y la trayectoria prevista del globo.» |
| Partir de algo que ya existe | «Toma el explorador que tenemos y adáptalo a otro mar, con otro nombre.» |
| Dejarlo operando solo | «Funciona cuando lo corro a mano. Ayúdame a que se actualice cada día y avise si algo falla.» |
| Publicar sin exponer claves | «Explícame paso a paso las llaves de GitHub y revisa que no salga ninguna contraseña.» |
| Sumarlo a mi portafolio | «Agrega la plataforma a mi sitio sin cambiar nada más y prepárame el mensaje para quien lo mantiene.» |

No necesitas saber programar para pedirlo. El agente necesita terminal, archivos y acceso a internet; ver imágenes ayuda mucho en la revisión visual.

<a id="plataformas-de-origen"></a>

## Plataformas de origen

- **dySWA Scope.** Corrientes, remolinos, temperatura, salinidad, clorofila y transporte sobre la plataforma argentina, actualizados cada día. [Web](https://sebacornnejo.github.io/dyswa-scope/) · [Código](https://github.com/sebacornnejo/dyswa-scope).
- **driftSWA Scope.** Simulaciones de derivadores a pedido, con dos motores para comparar y resultados que se pueden cerrar con contraseña. [Web](https://sebacornnejo.github.io/driftswa-scope/) · [Código](https://github.com/sebacornnejo/driftswa-scope).

El [documento de método](docs/method.md) vincula cada regla del skill con lo que ocurrió en esas plataformas.

## Arquitectura

Dos patrones cubren casi todos los pedidos. En ambos, el servidor de cálculo solo inicia conexiones y nunca las recibe.

```mermaid
flowchart TD
    F["Fuentes de datos"] --> C["Servidor de cálculo"]
    C -->|"git push"| P["Archivos estáticos en GitHub Pages"]
    P --> N["Navegador a bordo"]
    N -.->|"pedido, solo si hay simulador"| B["Buzón en la nube"]
    C -.->|"consulta y entrega"| B
    B -.->|"resultado"| N
```

El trabajo avanza por fases y cada una termina con algo comprobado.

```mermaid
flowchart TD
    A["1 · Reconocer"] --> M["2 · Medir lo dudoso"]
    M --> K["3 · Escribir el contrato"]
    K --> X["4 · Mapa, lógica, interfaz y datos en paralelo"]
    X --> I["5 · Integrar con datos reales"]
    I --> R["6 · Revisión de alguien externo"]
    R -->|"hallazgos"| X
    R --> G["7 · Publicar y comprobar desde afuera"]
    G --> O["8 · Dejar operando y ensayar fallas"]
    O --> E["9 · Entregar y volver a mirar"]
```

| Archivo o carpeta | Qué modificar |
| --- | --- |
| [SKILL.md](skills/build-ocean-scopes/SKILL.md) | Principios, rutas, fases y forma de informar |
| [intake.md](skills/build-ocean-scopes/references/intake.md) y [accounts.md](skills/build-ocean-scopes/references/accounts.md) | Qué preguntar, nombre, cuentas que hay que tener activas y dónde vive cada secreto |
| [architecture.md](skills/build-ocean-scopes/references/architecture.md), [formats.md](skills/build-ocean-scopes/references/formats.md) y [requests.md](skills/build-ocean-scopes/references/requests.md) | Patrones, límites gratuitos, contrato, formatos y simulaciones a pedido |
| [data.md](skills/build-ocean-scopes/references/data.md) y [weather.md](skills/build-ocean-scopes/references/weather.md) | Productos, errores científicos frecuentes y paso a la meteorología |
| [frontend.md](skills/build-ocean-scopes/references/frontend.md) y [design.md](skills/build-ocean-scopes/references/design.md) | TypeScript, HTML, CSS, WebGL, estética y textos |
| [github.md](skills/build-ocean-scopes/references/github.md) y [security.md](skills/build-ocean-scopes/references/security.md) | Repositorios, llaves SSH, publicación, portafolio y privacidad |
| [operations.md](skills/build-ocean-scopes/references/operations.md) y [testing.md](skills/build-ocean-scopes/references/testing.md) | Cron, apagones, avisos, vigilancia y pruebas |
| [orchestration.md](skills/build-ocean-scopes/references/orchestration.md) y [reuse.md](skills/build-ocean-scopes/references/reuse.md) | Reparto de módulos, encargos, revisión y reutilización |
| [lessons.md](skills/build-ocean-scopes/references/lessons.md) y [checklists.md](skills/build-ocean-scopes/references/checklists.md) | Errores conocidos y listas de control |
| [templates](skills/build-ocean-scopes/assets/templates/) y [scripts](skills/build-ocean-scopes/scripts/) | Esqueleto de proyecto y herramientas |

## Herramientas locales

| Script | Qué hace |
| --- | --- |
| [scaffold.py](skills/build-ocean-scopes/scripts/scaffold.py) | Crea un proyecto con contrato, datos, publicación y vigilancia. Con `--forecast` baja un pronóstico real de GFS |
| [budget.py](skills/build-ocean-scopes/scripts/budget.py) | Calcula la espera de la primera visita, el tamaño del sitio y el tráfico |
| [field_codec.py](skills/build-ocean-scopes/scripts/field_codec.py) | Convierte una grilla en un archivo liviano para el navegador |
| [check_release.py](skills/build-ocean-scopes/scripts/check_release.py) | Busca credenciales y datos privados sin mostrarlos, también en la historia de git |
| [check_site.py](skills/build-ocean-scopes/scripts/check_site.py) | Comprueba desde afuera que la web publicada está completa y al día |

Funcionan con Python 3.8 o posterior. `field_codec.py` y el proyecto generado necesitan NumPy, y la opción de pronóstico, también `eccodes`. El proyecto generado usa `bash`, `git`, `curl` y `flock`, que vienen en casi cualquier Linux. La web se compila con Node.

```bash
python3 skills/build-ocean-scopes/scripts/scaffold.py --name "Mi Scope" --slug mi-scope \
  --owner TU_USUARIO --region -65 -45 -50 -30 ./mi-scope
python3 mi-scope/pipeline/operar.py --sin-publicar
```

El skill no contiene credenciales y explica cómo mantenerlas fuera de los repositorios, los registros y las conversaciones.

## Agentes compatibles

Rutas documentadas consultadas el 26 de diciembre de 2026. Copia `build-ocean-scopes/` **dentro** de la ruta elegida. La documentación acredita el descubrimiento de paquetes. Queda pendiente la ejecución interactiva en los siete agentes.

| Agente | Ruta de proyecto o personal | Invocación |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) | `.agents/skills/` o `~/.agents/skills/` | `$build-ocean-scopes` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` o `~/.claude/skills/` | `/build-ocean-scopes` |
| [Antigravity CLI, agy](https://antigravity.google/docs/skills/) | `.agents/skills/` o `~/.gemini/antigravity-cli/skills/` | `/build-ocean-scopes` |
| [OpenCode](https://opencode.ai/docs/skills) | `.opencode/skills/` o `~/.config/opencode/skills/` | `@build-ocean-scopes` |
| [Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) | `.hermes/skills/` en un proyecto después de revisarlo y habilitar su confianza, o `~/.hermes/skills/` | `/build-ocean-scopes` |
| [OpenClaw](https://docs.openclaw.ai/tools/skills) | `<workspace>/skills/` o `~/.openclaw/skills/` | `/skill build-ocean-scopes` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md) | `.dsh/skills/`, `.agents/skills/` o `~/.dsh/skills/` | `/build-ocean-scopes` con el componente `tool-skill` del harness en vista previa |

Si un entorno carece de descubrimiento, pídele que lea [SKILL.md](skills/build-ocean-scopes/SKILL.md) y abra las referencias que necesite.

## Verificar e instalar

Desde la raíz del paquete, ejecuta `python3 -m unittest discover -s tests -v`. Las pruebas crean un proyecto, lo publican en un repositorio local y provocan fallas. El alcance y los límites están en [docs/review.md](docs/review.md).

Para instalar desde GitHub, usa este comando.

```bash
npx skills add sebacornnejo/ocean-scope-builder --skill build-ocean-scopes
```

También puedes descargarlo y copiar la carpeta a mano.

```bash
git clone https://github.com/sebacornnejo/ocean-scope-builder.git
```

---

<a id="english"></a>

# Build ocean and weather platforms

**by Anarcomedia** · Version 1.0.0

An agent skill for designing, building, publishing and maintaining web platforms that support research cruises and weather field campaigns. It collects the method behind two platforms in use: what to ask, what to measure, how to decide, how to split the work, what to review and how to leave everything running unattended.

Use it for a current viewer that updates itself, a simulator that takes requests from the ship, or the same idea applied to forecasts, radiosondes and storms. It assumes modest resources: a server without administrator rights, free plans and a slow satellite link.

## Get started

1. Copy [the skill folder](skills/build-ocean-scopes/) into your agent's skills directory. Keep the main instructions, references, templates and scripts together.
2. Ask the agent to use `build-ocean-scopes`. Tell it the region, the campaign dates, who will look at the site and what they need to decide with it.
3. You will get a proposal with its reasons and a short list of things only you can do, such as creating the repository and pasting a public key. Work continues in the meantime.

| Goal | Example prompt |
| --- | --- |
| A viewer for my cruise | “We sail in March between 20°S and 30°S. I want currents, temperature and the ship's position, on a phone with poor signal.” |
| A simulator that takes requests | “Anyone on board should be able to mark a point and a time, and see where a drifter goes in five days.” |
| Apply it to weather | “We launch radiosondes in January. I need upper-level wind by valid time and the predicted balloon track.” |
| Start from something that exists | “Take our explorer and adapt it to another sea, under another name.” |
| Leave it running | “It works when I run it by hand. Help me update it every day and get a warning if something fails.” |
| Publish without exposing keys | “Walk me through GitHub keys and check that no password gets out.” |
| Add it to my portfolio | “Add the platform to my site without changing anything else, and write the message for whoever maintains it.” |

You don't need to know how to program. The agent needs a terminal, file access and an internet connection. Being able to see images helps a great deal with visual review. The skill is written in Latin American Spanish and the agent answers in your language.

<a id="source-platforms"></a>

## Source platforms

- **dySWA Scope.** Currents, eddies, temperature, salinity, chlorophyll and transport over the Argentine shelf, updated daily. [Site](https://sebacornnejo.github.io/dyswa-scope/) · [Code](https://github.com/sebacornnejo/dyswa-scope).
- **driftSWA Scope.** Drifter simulations on request, with two engines to compare and results that can be locked with a password. [Site](https://sebacornnejo.github.io/driftswa-scope/) · [Code](https://github.com/sebacornnejo/driftswa-scope).

The [method notes](docs/method.md) link each rule in the skill to what happened on those platforms.

## How it works

Two patterns cover most requests. In both, the computing server only opens outgoing connections.

```mermaid
flowchart TD
    F["Data sources"] --> C["Computing server"]
    C -->|"git push"| P["Static files on GitHub Pages"]
    P --> N["Browser on board"]
    N -.->|"request, simulator only"| B["Cloud mailbox"]
    C -.->|"polls and delivers"| B
    B -.->|"result"| N
```

Work moves in phases, and each one ends with something verified.

```mermaid
flowchart TD
    A["1 · Survey"] --> M["2 · Measure the unknowns"]
    M --> K["3 · Write the contract"]
    K --> X["4 · Map, logic, interface and data in parallel"]
    X --> I["5 · Integrate with real data"]
    I --> R["6 · Outside review"]
    R -->|"findings"| X
    R --> G["7 · Publish and check from outside"]
    G --> O["8 · Leave it running and rehearse failures"]
    O --> E["9 · Hand over and look again"]
```

| File or folder | What to change |
| --- | --- |
| [SKILL.md](skills/build-ocean-scopes/SKILL.md) | Principles, routes, phases and reporting |
| [intake.md](skills/build-ocean-scopes/references/intake.md) and [accounts.md](skills/build-ocean-scopes/references/accounts.md) | What to ask, naming, accounts to keep active and where each secret lives |
| [architecture.md](skills/build-ocean-scopes/references/architecture.md), [formats.md](skills/build-ocean-scopes/references/formats.md) and [requests.md](skills/build-ocean-scopes/references/requests.md) | Patterns, free-tier limits, contract, formats and simulations on request |
| [data.md](skills/build-ocean-scopes/references/data.md) and [weather.md](skills/build-ocean-scopes/references/weather.md) | Products, common scientific mistakes and the move to weather |
| [frontend.md](skills/build-ocean-scopes/references/frontend.md) and [design.md](skills/build-ocean-scopes/references/design.md) | TypeScript, HTML, CSS, WebGL, visual design and wording |
| [github.md](skills/build-ocean-scopes/references/github.md) and [security.md](skills/build-ocean-scopes/references/security.md) | Repositories, SSH keys, publishing, portfolio and privacy |
| [operations.md](skills/build-ocean-scopes/references/operations.md) and [testing.md](skills/build-ocean-scopes/references/testing.md) | Cron, power cuts, notices, monitoring and tests |
| [orchestration.md](skills/build-ocean-scopes/references/orchestration.md) and [reuse.md](skills/build-ocean-scopes/references/reuse.md) | Splitting modules, briefs, review and reuse |
| [lessons.md](skills/build-ocean-scopes/references/lessons.md) and [checklists.md](skills/build-ocean-scopes/references/checklists.md) | Known errors and checklists |
| [templates](skills/build-ocean-scopes/assets/templates/) and [scripts](skills/build-ocean-scopes/scripts/) | Project skeleton and tools |

## Local tools

| Script | What it does |
| --- | --- |
| [scaffold.py](skills/build-ocean-scopes/scripts/scaffold.py) | Creates a project with contract, data, publishing and monitoring. With `--forecast` it downloads a real GFS forecast |
| [budget.py](skills/build-ocean-scopes/scripts/budget.py) | Estimates first-visit wait, site size and traffic |
| [field_codec.py](skills/build-ocean-scopes/scripts/field_codec.py) | Turns a grid into a small file for the browser |
| [check_release.py](skills/build-ocean-scopes/scripts/check_release.py) | Looks for credentials and private data without printing them, including git history |
| [check_site.py](skills/build-ocean-scopes/scripts/check_site.py) | Checks from outside that the published site is complete and up to date |

They run on Python 3.8 or later. `field_codec.py` and the generated project need NumPy, and the forecast option also needs `eccodes`. The generated project uses `bash`, `git`, `curl` and `flock`, present on almost any Linux. The site is built with Node.

```bash
python3 skills/build-ocean-scopes/scripts/scaffold.py --name "My Scope" --slug my-scope \
  --owner YOUR_USER --region -65 -45 -50 -30 ./my-scope
python3 my-scope/pipeline/operar.py --sin-publicar
```

The skill contains no credentials and explains how to keep them out of repositories, logs and conversations.

## Agent setup

Documented paths checked on 26 December 2026. Copy `build-ocean-scopes/` **into** the destination directory. The documentation confirms package discovery. Interactive runs in all seven agents are still pending.

| Agent | Project or personal destination | Invoke |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) | `.agents/skills/` or `~/.agents/skills/` | `$build-ocean-scopes` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` or `~/.claude/skills/` | `/build-ocean-scopes` |
| [Antigravity CLI](https://antigravity.google/docs/skills/) | `.agents/skills/` or `~/.gemini/antigravity-cli/skills/` | `/build-ocean-scopes` |
| [OpenCode](https://opencode.ai/docs/skills) | `.opencode/skills/` or `~/.config/opencode/skills/` | `@build-ocean-scopes` |
| [Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) | `.hermes/skills/` in a trusted project or `~/.hermes/skills/` | `/build-ocean-scopes` |
| [OpenClaw](https://docs.openclaw.ai/tools/skills) | `<workspace>/skills/` or `~/.openclaw/skills/` | `/skill build-ocean-scopes` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md) | `.dsh/skills/`, `.agents/skills/` or `~/.dsh/skills/` | `/build-ocean-scopes` with the preview harness's `tool-skill` |

If your agent does not discover skills, ask it to read [SKILL.md](skills/build-ocean-scopes/SKILL.md) and open the references it needs.

## Verify and install

From the package root, run `python3 -m unittest discover -s tests -v`. The tests create a project, publish it to a local repository and cause failures on purpose. Scope and limits are in [docs/review.md](docs/review.md).

Install from GitHub with the [skills CLI](https://github.com/vercel-labs/skills).

```bash
npx skills add sebacornnejo/ocean-scope-builder --skill build-ocean-scopes
```

You can also download it and copy the folder by hand.

```bash
git clone https://github.com/sebacornnejo/ocean-scope-builder.git
```
