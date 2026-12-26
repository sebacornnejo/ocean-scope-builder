# Pedidos de {{NAME}}

`reglas.json` guarda límites, opciones y combinaciones válidas. Lo leen la web, el buzón y el servidor de cálculo: ninguna de las tres partes tiene números propios.

```
navegador ──pedido──▶ buzón (función en la nube, base de datos y archivos con vencimiento) ◀──consulta── servidor de cálculo
          ◀─resultado─                                                                      ──resultado──▶
```

## Estados

`queued` → `running` → `ready` (vence a las `keepHours`) o `failed` con un motivo que la web sabe explicar.

## Público

| Ruta | Qué hace |
|---|---|
| `GET /v1/status` | última señal del servidor, hasta cuándo hay datos, cupos y avisos |
| `GET /v1/jobs`, `GET /v1/jobs/:id` | lista y ficha, sin datos de pedidos cerrados |
| `POST /v1/jobs` | crea; repetir el mismo envío devuelve el mismo pedido |
| `DELETE /v1/jobs/:id` | solo quien tiene el secreto que generó su navegador |
| `GET /v1/jobs/:id/:part` | una parte del resultado, inmutable |

## Servidor de cálculo (con clave)

`claim` reparte de forma atómica, `progress` y `failed` informan, `PUT` entrega cada parte, `done` cierra, `beat` publica el estado cada minuto.
Un pedido en curso sin novedades vuelve a la cola y al tercer intento queda fallado.

## Orden de las simulaciones

COMPLETAR el orden exacto en que un pedido se despliega en corridas. Un mismo archivo de casos lo prueba en TypeScript y en Python.

## Partes del resultado

`summary` (pocos KB, se baja al abrir) y las pesadas a pedido. COMPLETAR formatos.
