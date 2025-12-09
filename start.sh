#!/bin/bash

echo " Starting ML Platform..."
echo "=========================="
echo ""

echo "1. Stopping any running containers..."
docker-compose -f docker-compose.simple.yml down 2>/dev/null

echo "2. Building Docker images..."
docker-compose -f docker-compose.simple.yml build --no-cache

echo "3. Starting all services..."
docker-compose -f docker-compose.simple.yml up -d

echo ""
echo " Waiting for services to start (15 seconds)..."
sleep 15

echo ""
echo " ML Platform started!"
echo ""
echo "Quick check:"
for port in 8000 8001 8002; do
    service=""
    case $port in
        8000) service="API Gateway" ;;
        8001) service="ML Inference" ;;
        8002) service="Data Storage" ;;
    esac
    
    echo -n "  $service: "
    if curl -s http://localhost:$port/health >/dev/null 2>&1; then
        echo "correct"
    else
        echo "incorrect (may need more time)"
    fi
done

echo ""
echo " Access URLs:"
echo "   API:        http://localhost:8000"
echo "   Monitoring: http://localhost:3000 (admin/admin)"
echo "   Metrics:    http://localhost:9090"
echo ""
echo " Run './run.sh test' to verify everything works"
