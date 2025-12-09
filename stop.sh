#!/bin/bash

echo " Stopping ML Platform..."
echo "========================="
echo ""

echo "1. Stopping containers..."
docker-compose -f docker-compose.simple.yml down

echo "2. Cleaning up..."
docker system prune -f 2>/dev/null

echo ""
echo " ML Platform stopped!"
