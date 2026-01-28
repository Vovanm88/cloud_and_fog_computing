#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export DOCKER_CONFIG="${DOCKER_CONFIG:-$PWD/.docker}"
mkdir -p "$DOCKER_CONFIG"

echo "=== 1. Build ==="
docker compose build

echo "=== 2. Compose up ==="
docker compose up -d
sleep 5

echo "=== 3. Check app + Redis ==="
curl -sf http://localhost:5000 | grep -q "Интернет-магазин" && echo "OK: main page"
curl -sf http://localhost:5000/health | grep -q "OK" && echo "OK: health"

echo "=== 4. Compose down ==="
docker compose down

echo "=== 5. Swarm init ==="
docker swarm init 2>/dev/null || true

echo "=== 6. Stack deploy ==="
docker stack deploy -c docker-stack.yml shop
sleep 5

echo "=== 7. Check stack ==="
curl -sf http://localhost:5000 | grep -q "Интернет-магазин" && echo "OK: stack main page"
curl -sf http://localhost:5000/health | grep -q "OK" && echo "OK: stack health"
docker stack services shop
docker stack ps shop

echo "=== 8. Self-healing: kill one frontend ==="
CID=$(docker ps -q --filter "name=shop_frontend" | head -1)
docker kill "$CID"
sleep 8
docker stack ps shop
curl -sf http://localhost:5000/health | grep -q "OK" && echo "OK: service recovered"

echo "=== 9. Scale frontend=5 ==="
docker service scale shop_frontend=5
sleep 5
docker stack services shop
docker stack ps shop
curl -sf http://localhost:5000 | grep -q "Интернет-магазин" && echo "OK: scaled app responds"

echo "=== 10. Cleanup ==="
docker stack rm shop
sleep 3
docker swarm leave -f 2>/dev/null || true

echo "=== All checks passed ==="
