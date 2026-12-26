#!/usr/bin/env bash
# Демонстрационные запросы: >=5 заказов и >=3 complete.
set -e
BASE=${BASE:-http://localhost:8000}

declare -a IDS
DRINKS=(espresso cappuccino tea)
for i in 1 2 3 4 5 6; do
  drink=${DRINKS[$((i % 3))]}
  qty=$(( (i % 5) + 1 ))
  resp=$(curl -s -X POST "$BASE/orders" -H 'Content-Type: application/json' \
    -d "{\"drink\": \"$drink\", \"quantity\": $qty}")
  echo "$resp"
  IDS+=("$(echo "$resp" | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')")
done

echo "--- complete x3+ ---"
for id in "${IDS[@]}"; do
  curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/$id/complete"
done

echo "--- повторный complete (ожидаем 409) ---"
curl -s -w ' [%{http_code}]\n' -X POST "$BASE/orders/${IDS[0]}/complete"

echo "--- order_id первого заказа для поиска в логах ---"
echo "${IDS[0]}"
