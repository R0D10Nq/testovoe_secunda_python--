#!/usr/bin/env bash
set -Eeuo pipefail

IMAGE="directory-api"
CONTAINER="directory-api"
API_KEY="${API_KEY:-secret-key}"
PORT="${PORT:-8000}"
SEED_ON_STARTUP="${SEED_ON_STARTUP:-true}"

log() { echo -e "\n==> $*"; }

log "Собираем образ: $IMAGE"
docker build -t "$IMAGE" .

log "Останавливаем старый контейнер, если есть"
docker rm -f "$CONTAINER" >/dev/null 2>&1 || true

log "Запускаем контейнер: $CONTAINER"
docker run -d --name "$CONTAINER" --rm \
  -e API_KEY="$API_KEY" \
  -e SEED_ON_STARTUP="$SEED_ON_STARTUP" \
  -p "$PORT:8000" "$IMAGE"

log "Ждём, пока API поднимется на http://127.0.0.1:$PORT ..."
READY=0
for i in $(seq 1 60); do
  if curl -fsS -H "X-API-Key: $API_KEY" "http://127.0.0.1:$PORT/buildings/" >/dev/null 2>&1; then
    READY=1
    break
  fi
  sleep 1
  printf "."
done
if [ "$READY" -ne 1 ]; then
  echo -e "\nAPI не успел подняться вовремя. Последние логи:" >&2
  docker logs --tail 200 "$CONTAINER" || true
  exit 1
fi

echo ""
log "API готов"

FAILS=0
req() {
  local name="$1"; shift
  log "$name"
  # Выполняем команду без запуска login-shell, чтобы не подхватывать проблемный ~/.bashrc
  if ! eval "$*"; then
    echo "Ошибка: $name" >&2
    FAILS=$((FAILS+1))
  fi
}

# Smoke-тесты
req "GET /buildings" \
  "curl -sS -H 'X-API-Key: $API_KEY' 'http://127.0.0.1:$PORT/buildings/'"

req "GET /organizations?building_id=1" \
  "curl -sS -H 'X-API-Key: $API_KEY' 'http://127.0.0.1:$PORT/organizations/?building_id=1'"

req "GET /organizations?activity_id=1&include_descendants=true" \
  "curl -sS -H 'X-API-Key: $API_KEY' 'http://127.0.0.1:$PORT/organizations/?activity_id=1&include_descendants=true'"

req "GET /organizations?activity_name=Еда&include_descendants=true" \
  "curl -sS -H 'X-API-Key: $API_KEY' -G 'http://127.0.0.1:$PORT/organizations/' --data-urlencode 'activity_name=Еда' --data 'include_descendants=true'"

req "GET /organizations/1" \
  "curl -sS -H 'X-API-Key: $API_KEY' 'http://127.0.0.1:$PORT/organizations/1'"

req "GET /organizations/search?query=ООО" \
  "curl -sS -H 'X-API-Key: $API_KEY' -G 'http://127.0.0.1:$PORT/organizations/search' --data-urlencode 'query=ООО'"

req "GET /organizations/nearby" \
  "curl -sS -H 'X-API-Key: $API_KEY' 'http://127.0.0.1:$PORT/organizations/nearby?lat=55.7522&lon=37.6156&radius_km=3'"

req "GET /organizations/within-rectangle" \
  "curl -sS -H 'X-API-Key: $API_KEY' 'http://127.0.0.1:$PORT/organizations/within-rectangle?min_lat=55.74&max_lat=55.77&min_lon=37.58&max_lon=37.63'"

log "Последние логи контейнера"
docker logs --tail 50 "$CONTAINER" || true

if [ "$FAILS" -gt 0 ]; then
  echo -e "\nSmoke-тесты завершились с $FAILS ошибками" >&2
  exit 2
else
  echo -e "\nSmoke-тесты прошли успешно"
fi
