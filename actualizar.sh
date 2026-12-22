#!/usr/bin/env bash
# CGI endpoint: ligero y rápido para sincronización a pedido de Loto (estilo clima/actualizar.sh).
# Ejecutar bajo Nginx/fcgiwrap. Respeta un lock para evitar corridas simultáneas.

echo "Content-Type: application/json; charset=utf-8"
echo "Access-Control-Allow-Origin: *"
echo ""

DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
LOG_FILE="${DIR}/error_sync.log"
LOCK_FILE="/tmp/kina_loto_sync.lock"

(
  flock -n 9 || exit 0
  cd "${DIR}" && python3 sync_loto.py >> "${LOG_FILE}" 2>&1 && python3 build.py >> "${LOG_FILE}" 2>&1
) 9>"${LOCK_FILE}" || true

if [[ -f "${DIR}/data/loto_latest.json" ]]; then
  cat "${DIR}/data/loto_latest.json"
else
  echo '{"error": "No hay datos de Loto disponibles"}'
fi
