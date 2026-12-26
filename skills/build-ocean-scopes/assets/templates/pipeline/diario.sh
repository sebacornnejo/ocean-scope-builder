#!/usr/bin/env bash
# Lo que llama cron. Una sola corrida a la vez; el detalle queda en registro/.
# Las horas son del servidor, y las fuentes publican en UTC: mira `date` y convierte.
#   {{CRON}}  /bin/bash RUTA/pipeline/diario.sh >/dev/null 2>&1
#   10 * * * *        /bin/bash RUTA/pipeline/diario.sh --ponerse-al-dia >/dev/null 2>&1
set -Eeuo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PY:-python3}"                                      # cron no activa conda: pon aquí la ruta completa del entorno
mkdir -p "$RAIZ/registro"
# --ponerse-al-dia: solo corre si hace más de {{CATCHUP}} minutos que no se publica (el servidor estuvo caído o sin red)
if [[ "${1:-}" == --ponerse-al-dia ]]; then
  shift; [[ -z "$(find "$RAIZ/registro/.publicado" -mmin -{{CATCHUP}} 2>/dev/null)" ]] || exit 0
fi
exec 9>"$RAIZ/registro/.candado"
flock -n 9 || { echo "Ya hay una corrida en marcha" >&2; exit 0; }
export PY PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
# Tope general: si algo se cuelga, la próxima corrida no puede quedar trabada detrás
nice -n 10 timeout -k 120 {{LIMIT}} "$PY" "$RAIZ/pipeline/operar.py" "$@" >"$RAIZ/registro/$(date -u +%F_%H%MZ).log" 2>&1
