# Método y origen

El skill recoge lo que funcionó al construir dos plataformas para el Atlántico Sudoccidental en diciembre de 2026. Cada regla tiene detrás una decisión, una medición o un error corregido.

## Dos casos

| | [dySWA Scope](https://github.com/sebacornnejo/dyswa-scope) | [driftSWA Scope](https://github.com/sebacornnejo/driftswa-scope) |
| --- | --- | --- |
| Pregunta | ¿A dónde me conviene ir hoy? | Si suelto un derivador aquí y ahora, ¿por dónde pasa? |
| Patrón | Explorador estático | Simulador con buzón |
| Datos | Altimetría, satélite, reanálisis; ventana de 15 días | Corrientes observadas y pronosticadas, viento y oleaje |
| Primera visita | Cerca de 560 KB | Resumen de un resultado en menos de 45 KB |
| Mapa | MapLibre para la cámara y capas WebGL2 propias | La misma base, más trayectorias en textura |
| Operación | Varias corridas por día desde cron | Servicio que consulta un buzón cada 10 s |
| Costo mensual | Cero | Cero |
| Pruebas | 104 unitarias y 287 comprobaciones de recorrido | 136 unitarias, 101 del buzón, motores, servicio y recorrido |

La segunda partió de una copia podada de la primera. La base del mapa, la navegación, la descarga resistente y la operación se conservaron.

## De dónde sale cada regla

| Regla | Qué pasó | Dónde quedó |
| --- | --- | --- |
| Quién la usa manda | El uso previsto era un teléfono en cubierta, con sol y poca señal. Definió peso, tamaño de botones y coordenadas a mano | [Encargo](../skills/build-ocean-scopes/references/intake.md) y [frontend](../skills/build-ocean-scopes/references/frontend.md) |
| El servidor solo sale | No había permisos de administrador y el equipo era compartido. Un buzón externo evitó abrir puertos | [Arquitectura](../skills/build-ocean-scopes/references/architecture.md) y [pedidos](../skills/build-ocean-scopes/references/requests.md) |
| El peso manda | Un campo de 8 bits recortado pesa 37 KB y además permite leer el valor bajo el barco | [Formatos](../skills/build-ocean-scopes/references/formats.md) |
| Nunca en blanco | Ensayos con fuentes caídas, archivos truncados y diez días sin red | [Operación](../skills/build-ocean-scopes/references/operations.md) |
| Contrato primero | Módulos escritos por separado encajaron porque las firmas estaban cerradas | [Formatos](../skills/build-ocean-scopes/references/formats.md) y [orquestación](../skills/build-ocean-scopes/references/orchestration.md) |
| Contrastar cada número | Aparecieron una corriente sumada dos veces y un escalón falso en la altura del mar | [Datos](../skills/build-ocean-scopes/references/data.md) |
| Revisión externa | Quince hallazgos que las pruebas no veían, varios sobre rumbos y operación | [Orquestación](../skills/build-ocean-scopes/references/orchestration.md) |
| Ninguna credencial sale | Un archivo heredado tenía claves escritas en el código | [Cuentas](../skills/build-ocean-scopes/references/accounts.md) y [seguridad](../skills/build-ocean-scopes/references/security.md) |
| Una llave por repositorio | Permitió dar acceso de escritura limitado y retirar la del portafolio al terminar | [GitHub](../skills/build-ocean-scopes/references/github.md) |
| Mensaje para el portafolio | El sitio se genera desde otra fuente y podía borrar la entrada nueva | [GitHub](../skills/build-ocean-scopes/references/github.md) |
| Español neutro | Los primeros textos salieron con una variedad regional que no correspondía | [Diseño](../skills/build-ocean-scopes/references/design.md) |
| «Funciona sola» se dice después | Publicar es un día. Comprobar que opera sin ayuda lleva varios | [Operación](../skills/build-ocean-scopes/references/operations.md) |

## Decisiones que conviene volver a pensar

- **GitHub Pages** alcanza para decenas o cientos de personas. Con datos privados o tráfico cercano a 100 GB por mes hace falta otro alojamiento.
- **Sin framework de interfaz** funcionó con dos aplicaciones medianas. Un equipo que ya domina uno puede preferirlo si respeta el presupuesto de peso.
- **Los coeficientes de deriva** salen de la literatura. En la segunda plataforma siguen sin calibrarse con boyas de la región.
- **La parte meteorológica** es una extensión razonada, apoyada en productos consultados. No hay todavía una plataforma atmosférica construida con este método.

## Fuentes técnicas

Límites y servicios consultados el 26 de diciembre de 2026: [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [llaves de despliegue](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys), [horarios de Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule), [Workers](https://developers.cloudflare.com/workers/platform/limits/), [KV](https://developers.cloudflare.com/kv/platform/limits/) y [D1](https://developers.cloudflare.com/d1/platform/pricing/). Las fuentes de datos están en [cuentas](../skills/build-ocean-scopes/references/accounts.md) y [meteorología](../skills/build-ocean-scopes/references/weather.md).

La estructura del paquete sigue la de [Ocean Paper Reader](https://github.com/sebacornnejo/ocean-paper-reader).
