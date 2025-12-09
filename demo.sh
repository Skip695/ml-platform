#!/bin/bash

echo " ML Platform Demo"
echo "=================="
echo ""
echo "This demo will show the full workflow of the ML Platform."
echo ""

# Step 1: Check services
echo "Step 1: Checking services..."
docker-compose -f docker-compose.simple.yml ps 2>/dev/null || docker ps | grep ml_
echo ""

# Step 2: Health checks
echo "Step 2: Service Health Checks..."
echo ""
curl -s http://localhost:8000/health | grep -o '"status":"[^"]*"' | cut -d'"' -f4 | xargs echo "API Gateway:"
curl -s http://localhost:8001/health | grep -o '"status":"[^"]*"' | cut -d'"' -f4 | xargs echo "ML Inference:"
curl -s http://localhost:8002/health | grep -o '"status":"[^"]*"' | cut -d'"' -f4 | xargs echo "Data Storage:"
echo ""

# Step 3: Make predictions
echo "Step 3: Making Predictions..."
echo ""

PREDICTIONS=(
    '{"area": 45.5, "rooms": 1, "floor": 3, "district": "studio"}'
    '{"area": 65.0, "rooms": 2, "floor": 5, "district": "standard"}'
    '{"area": 85.5, "rooms": 3, "floor": 8, "district": "comfort"}'
    '{"area": 120.0, "rooms": 4, "floor": 12, "district": "luxury"}'
)

for i in "${!PREDICTIONS[@]}"; do
    echo "Prediction $((i+1)):"
    echo "Request: ${PREDICTIONS[$i]}"
    RESPONSE=$(curl -s -X POST http://localhost:8000/predict \
      -H "Content-Type: application/json" \
      -d "${PREDICTIONS[$i]}")
    
    PRICE=$(echo "$RESPONSE" | grep -o '"predicted_price":[0-9.]*' | cut -d: -f2)
    if [ -n "$PRICE" ]; then
        printf "Response: Price: \033[1;32m$%'.2f USD\033[0m\n" $PRICE
    else
        echo "Response: $RESPONSE"
    fi
    echo ""
    sleep 1
done

# Step 4: Show stored data
echo "Step 4: Checking Stored Predictions..."
echo ""
COUNT=$(curl -s http://localhost:8002/predictions/count 2>/dev/null | grep -o '"count":[0-9]*' | cut -d: -f2 || echo "0")
echo "Total predictions stored: $COUNT"
echo ""

# Step 5: Show system info
echo "Step 5: System Information"
echo "=========================="
echo ""
echo " Access URLs:"
echo " API Gateway:    http://localhost:8000"
echo " ML Inference:   http://localhost:8001"
echo " Data Storage:   http://localhost:8002"
echo " Prometheus:     http://localhost:9090"
echo " Grafana:        http://localhost:3000 (admin/admin)"
echo ""
echo " Databases:"
echo " PostgreSQL:     localhost:5432"
echo " Redis:          localhost:6379"
echo ""
echo " Quick Test Command:"
echo 'curl -X POST http://localhost:8000/predict \'
echo '  -H "Content-Type: application/json" \'
echo '  -d '\''{"area": 55.5, "rooms": 2, "floor": 4, "district": "demo"}'\'''
echo ""
echo " Demo completed successfully!"
