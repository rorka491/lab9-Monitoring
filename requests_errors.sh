#!/usr/bin/env bash
# Генерация запросов: успешные + ошибки (4xx), для наполнения дашборда Grafana.
set -u
BASE=${BASE:-http://localhost:8000}

echo "===== 1. Успешные заказы (201) ====="
IDS=()
for i in $(seq 1 8); do
  resp=$(curl -s -X POST "$BASE/orders" -H 'Content-Type: application/json' \
    -d '{"drink": "espresso", "quantity": 2}')
  echo "$resp"
  IDS+=("$(echo "$resp" | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')")
done

echo "===== 2. Успешные complete (200) ====="
for id in "${IDS[@]:0:4}"; do
  curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/$id/complete"
done

echo "===== 3. Ошибка 409: complete уже выполненного ====="
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/${IDS[0]}/complete"
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/${IDS[1]}/complete"

echo "===== 4. Ошибка 404: несуществующий заказ ====="
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/00000000-0000-0000-0000-000000000000/complete"
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/11111111-1111-1111-1111-111111111111/complete"
curl -s -w ' [%{http_code}]\n' "$BASE/orders/no-such-route"

echo "===== 5. Ошибка 422: quantity вне диапазона ====="
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders" -H 'Content-Type: application/json' \
  -d '{"drink": "tea", "quantity": 0}'
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders" -H 'Content-Type: application/json' \
  -d '{"drink": "tea", "quantity": 11}'
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders" -H 'Content-Type: application/json' \
  -d '{"drink": "tea"}'

echo "===== 6. Ошибка 422: неизвестный напиток ====="
for drink in latte mocha americano; do
  curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders" -H 'Content-Type: application/json' \
    -d "{\"drink\": \"$drink\", \"quantity\": 1}"
done

echo "===== 7. Ошибка 405: GET на POST-эндпоинт ====="
curl -s -w ' [%{http_code}]\n' "$BASE/orders"

echo "===== 8. Ошибка 404: несуществующий маршрут ====="
for path in /admin /orders/123 /healthz /favicon.ico; do
  curl -s -o /dev/null -w "$path [%{http_code}]\n" "$BASE$path"
done

echo
echo "===== Итоговые метрики ====="
curl -s "$BASE/metrics" | grep -E "^http_requests_total"
