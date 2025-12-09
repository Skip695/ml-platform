#!/bin/bash

echo " Simple ML Platform Monitor"
echo "============================="
echo ""

while true; do
    clear
    echo "$(date)"
    echo "========================"
    echo ""
    
    # Health checks
    echo "Service Health:"
    for port in 8000 8001 8002; do
        service=""
        case $port in
            8000) service="API Gateway" ;;
            8001) service="ML Inference" ;;
            8002) service="Data Storage" ;;
        esac
        
        echo -n "  $service: "
        if curl -s http://localhost:$port/health >/dev/null; then
            echo "correct"
        else
            echo "incorrect"
        fi
    done
    echo ""
    
    # Metrics
    echo "Metrics Summary:"
    echo -n "  HTTP Requests: "
    curl -s http://localhost:8000/metrics 2>/dev/null | grep "http_requests_total" | head -1 | cut -d' ' -f2 || echo "0"
    
    echo -n "  ML Predictions: "
    curl -s http://localhost:8001/metrics 2>/dev/null | grep "ml_predictions_total" | head -1 | cut -d' ' -f2 || echo "0"
    
    echo -n "  DB Operations: "
    curl -s http://localhost:8002/metrics 2>/dev/null | grep "db_operations_total" | head -1 | cut -d' ' -f2 || echo "0"
    echo ""
    
    # Storage
    echo "Data Storage:"
    count=$(curl -s http://localhost:8002/predictions/count 2>/dev/null | grep -o '"count":[0-9]*' | cut -d: -f2 || echo "0")
    echo "  Predictions stored: $count"
    echo ""
    
    echo "Press Ctrl+C to exit. Refreshing in 10 seconds..."
    sleep 10
done
