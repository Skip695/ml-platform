#!/bin/bash

echo " ML Platform Control Script"
echo "============================="

case "$1" in
    start)
        echo "Starting ML Platform..."
        docker-compose -f docker-compose.simple.yml up -d --build
        echo "Waiting for services..."
        sleep 15
        echo " Services started!"
        ;;
        
    stop)
        echo "Stopping ML Platform..."
        docker-compose -f docker-compose.simple.yml down
        echo " Services stopped!"
        ;;
        
    test)
        echo "Testing ML Platform..."
        echo ""
        echo "1. Health checks:"
        curl -s http://localhost:8000/health && echo " - API Gateway correct" || echo " - API Gateway incorrect"
        curl -s http://localhost:8001/health && echo " - ML Inference correct" || echo " - ML Inference incorrect"
        curl -s http://localhost:8002/health && echo " - Data Storage correct" || echo " - Data Storage incorrect"
        
        echo ""
        echo "2. Test prediction:"
        curl -X POST http://localhost:8000/predict \
          -H "Content-Type: application/json" \
          -d '{"area": 65.5, "rooms": 2, "floor": 5, "district": "test"}' \
          -s | jq . 2>/dev/null || echo "   Response received"
        
        echo ""
        echo "3. Check data:"
        curl -s http://localhost:8002/predictions/count | jq . 2>/dev/null || echo "   Data count"
        ;;
        
    logs)
        echo "Showing logs..."
        docker-compose -f docker-compose.simple.yml logs -f
        ;;
        
    status)
        echo "Service Status:"
        docker-compose -f docker-compose.simple.yml ps
        ;;
        
    *)
        echo "Usage: $0 {start|stop|test|logs|status}"
        echo ""
        echo "Commands:"
        echo "  start    - Start all services"
        echo "  stop     - Stop all services"
        echo "  test     - Run basic tests"
        echo "  logs     - Show logs"
        echo "  status   - Show status"
        exit 1
        ;;
esac
