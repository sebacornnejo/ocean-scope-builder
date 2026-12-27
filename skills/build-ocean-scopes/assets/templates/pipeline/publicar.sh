#!/usr/bin/env bash
# Publica la app (app/) y los datos en la rama gh-pages, siempre como un único commit: el repositorio no acumula historia de datos.
set -Eeuo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; RAIZ="$(dirname "$AQUI")"
REPO="${REPO:-git@github.com:{{OWNER}}/{{SLUG}}.git}"
WEB="${WEB:-https://{{OWNER}}.github.io/{{SLUG}}}"
LLAVE="${LLAVE:-$HOME/.ssh/{{KEY}}}"
PY="${PY:-python3}"
ESPERAS="${ESPERAS:-30}"
PUB="$RAIZ/publicacion"
export GIT_DIR="$RAIZ/.git-publicacion" GIT_WORK_TREE="$PUB"
# github_host: la clave pública de GitHub, comprobada una vez. Así la conexión no depende del known_hosts de nadie
export GIT_SSH_COMMAND="ssh -i $LLAVE -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=30 -o UserKnownHostsFile=$AQUI/github_host -o StrictHostKeyChecking=yes -o CheckHostIP=no -o UpdateHostKeys=no"
export GIT_AUTHOR_NAME="{{OWNER}}" GIT_AUTHOR_EMAIL="{{EMAIL}}"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"

# Los archivos temporales, en carpeta propia: /tmp es del sistema, lo usan todos y puede llenarse
export TMPDIR="$RAIZ/trabajo/tmp"; mkdir -p "$TMPDIR"
# Una publicación por vez, venga de cron o a mano
mkdir -p "$RAIZ/registro"; exec 8>"$RAIZ/registro/.publicar"
flock -w 1500 8 || { echo "Hay otra publicación en marcha" >&2; exit 1; }

[[ -f "$RAIZ/app/index.html" ]] || { echo "Falta la app compilada: copia web/dist/ a app/" >&2; exit 1; }
rm -rf "${PUB:?}.nuevo"; mkdir -p "$PUB.nuevo"
cp -a "$RAIZ/app/." "$PUB.nuevo/"; touch "$PUB.nuevo/.nojekyll"
"$PY" "$AQUI/reunir.py" "${ALMACEN:-$RAIZ/almacen}/data" "$PUB.nuevo/data" "$PUB/data"
# palabras propias que no deben salir (servidor, usuario, dominio): lista fuera del repositorio
RESERVADAS="${RESERVADAS:-$HOME/.config/{{SLUG}}/reservadas.txt}"
REVISAR=(--dist)
if [[ -f "$RESERVADAS" ]]; then REVISAR+=(--deny "$RESERVADAS"); else echo "aviso: sin $(basename "$RESERVADAS"), no se buscan palabras propias"; fi
# CLAVE: archivo con la clave del buzón, si hay uno. Se busca su valor exacto
[[ -z "${CLAVE:-}" ]] || REVISAR+=(--secret "$CLAVE")
"$PY" "$AQUI/revisar.py" "$PUB.nuevo" "${REVISAR[@]}" || { echo "No se publica: hay algo que revisar" >&2; exit 1; }
rm -rf "${PUB:?}"; mv "$PUB.nuevo" "$PUB"

# Un corte de luz puede dejar un candado o un índice roto: es una copia descartable, se rehace
descartar() { rm -rf "${GIT_DIR:?}"; }
armar() { [[ -d "$GIT_DIR" ]] || { git init -q && git config gc.auto 0; } && git add -A && ARBOL="$(git write-tree)"; }
confirmar() { COMMIT="$(git commit-tree "$ARBOL" -m "Publicación $(date -u +%F)")"; }
rm -f "${GIT_DIR:?}"/*.lock
armar || { echo "Se rehace .git-publicacion"; descartar; armar; }
confirmar
for i in 1 2 3; do
  git push -q -f "$REPO" "$COMMIT:refs/heads/gh-pages" && break
  [[ $i == 3 ]] && { echo "No se pudo subir a GitHub" >&2; exit 1; }
  sleep $((30 * i))
  # puede ser la red, pero también un objeto dañado por un apagón: se intenta con una copia nueva
  descartar; armar && confirmar
done
{ git update-ref refs/heads/publicado "$COMMIT" && git reflog expire --expire=now --all && git gc -q --prune=now; } || descartar
echo "subido: $(du -sh "$PUB" | cut -f1) en $(find "$PUB" -type f | wc -l) archivos"

# GitHub tarda uno o dos minutos en servirlo: se comprueba desde afuera, página y datos
for i in $(seq 1 "$ESPERAS"); do
  if curl -fsS -m 20 "$WEB/index.html?t=$RANDOM$i" 2>/dev/null | cmp -s - "$PUB/index.html" &&
     curl -fsS -m 20 "$WEB/data/manifest.json?t=$RANDOM$i" 2>/dev/null | cmp -s - "$PUB/data/manifest.json"; then
    touch "$RAIZ/registro/.publicado"; echo "en línea: $WEB/"; exit 0
  fi
  sleep 20
done
echo "Subido, pero la web todavía no muestra la versión nueva" >&2; exit 1
