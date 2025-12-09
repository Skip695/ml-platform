#!/bin/bash

# Simple ML Platform prediction script
# Usage: ./ml_predict.sh <area> <rooms> [floor] [district]

AREA=${1:-65.5}
ROOMS=${2:-2}
FLOOR=${3:-5}
DISTRICT=${4:-"center"}

echo " ML Platform Prediction Request"
echo "================================="
echo ""
echo "Parameters:"
echo "  Area:      $AREA m²"
echo "  Rooms:     $ROOMS"
echo "  Floor:     $FLOOR"
echo "  District:  $DISTRICT"
echo ""

echo "Sending request..."
echo ""

RESPONSE=$(curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d "{\"area\": $AREA, \"rooms\": $ROOMS, \"floor\": $FLOOR, \"district\": \"$DISTRICT\"}")

# Extract price from JSON without jq
PRICE=$(echo "$RESPONSE" | grep -o '"predicted_price":[0-9.]*' | cut -d: -f2)
MODEL=$(echo "$RESPONSE" | grep -o '"model_version":"[^"]*"' | cut -d'"' -f4)

if [ -n "$PRICE" ]; then
    echo " PREDICTION SUCCESSFUL!"
    echo ""
    printf " Estimated Price: \033[1;32m$%'.2f USD\033[0m\n" $PRICE
    echo " Model Version: $MODEL"
    echo " Currency: USD"
    echo ""
    echo " Request stored in data storage"
else
    echo "  Response: $RESPONSE"
fi

echo ""
echo "Quick commands:"
echo "  Check all predictions: curl http://localhost:8002/predictions"
echo "  Health check: curl http://localhost:8000/health"
