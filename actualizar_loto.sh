#!/usr/bin/env bash
# Sincroniza sorteos oficiales de Loto Chile desde la IP local (Chile),
# reconstruye index.html y hace commit + push solo si hay datos nuevos.
# Se puede correr a pedido (`kina-sync`) o desde cron (mar/jue/dom 22:15 CLT).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
LOG_FILE="${REPO_DIR}/loto_sync.log"
LOCK_FILE="/tmp/kina_loto_sync.lock"

exec 9>"${LOCK_FILE}"
if ! flock -n 9; then
  echo "[$(date '+%F %T')] Otra sincronización ya está en curso; omitiendo."
  exit 0
fi

cd "${REPO_DIR}"
echo "[$(date '+%F %T')] Iniciando sincronización de Loto..."

# Traer posibles commits automáticos de Kino desde GitHub Actions
git pull --ff-only origin master

# Sincronizar Loto (requiere IP chilena; en GitHub Actions polla.cl suele bloquear)
python3 sync_loto.py

# Reconstruir index.html con los datos más recientes de Kino y Loto
python3 build.py

# Commit + push solo si hubo cambios reales en los archivos de Loto o index.html
if [[ -n "$(git status --porcelain data/loto_draws.json data/loto_latest.json index.html)" ]]; then
  git add data/loto_draws.json data/loto_latest.json index.html
  git commit -m "chore(data): sincronizar sorteos oficiales de Loto ($(date '+%Y-%m-%d'))"
  git push origin master
  echo "[$(date '+%F %T')] Cambios enviados a origin/master (GitHub Pages se actualizará solo)."
else
  echo "[$(date '+%F %T')] Sin sorteos nuevos de Loto."
fi
