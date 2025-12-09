#!/bin/bash

echo "📊 Setting up Grafana Dashboard for ML Platform..."

# Ждем Grafana
echo "Waiting for Grafana..."
until curl -s http://localhost:3000/api/health > /dev/null; do
    sleep 5
done

echo "Grafana is ready!"

# Создаем источник данных Prometheus
echo "Creating Prometheus datasource..."
DATASOURCE_RESPONSE=$(curl -s -X POST \
  http://admin:admin@localhost:3000/api/datasources \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ML-Prometheus",
    "type": "prometheus",
    "url": "http://ml_prometheus:9090",
    "access": "proxy",
    "isDefault": true,
    "jsonData": {
      "timeInterval": "15s",
      "queryTimeout": "60s"
    }
  }')

if echo "$DATASOURCE_RESPONSE" | grep -q '"id"'; then
    echo "✅ Prometheus datasource created"
else
    echo "⚠️ Datasource may already exist"
fi

# Создаем дашборд
echo "Creating ML Platform Dashboard..."

DASHBOARD_JSON='{
  "dashboard": {
    "title": "ML Platform Monitoring",
    "tags": ["ml", "microservices", "monitoring"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "Service Health",
        "type": "stat",
        "gridPos": {"h": 8, "w": 24, "x": 0, "y": 0},
        "targets": [{
          "expr": "up{job=\"ml-platform\"}",
          "legendFormat": "{{instance}}",
          "refId": "A"
        }],
        "fieldConfig": {
          "defaults": {
            "color": {
              "mode": "thresholds"
            },
            "mappings": [
              {
                "type": "value",
                "options": {
                  "0": {"text": "❌ DOWN"},
                  "1": {"text": "✅ UP"}
                }
              }
            ],
            "thresholds": {
              "mode": "absolute",
              "steps": [
                {"color": "red", "value": null},
                {"color": "green", "value": 1}
              ]
            }
          }
        }
      },
      {
        "id": 2,
        "title": "ML Predictions Rate",
        "type": "graph",
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8},
        "targets": [{
          "expr": "rate(ml_predictions_total[5m])",
          "legendFormat": "Predictions/sec",
          "refId": "A"
        }]
      },
      {
        "id": 3,
        "title": "Prediction Errors",
        "type": "stat",
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 8},
        "targets": [{
          "expr": "ml_prediction_errors_total",
          "legendFormat": "Total Errors",
          "refId": "A"
        }],
        "fieldConfig": {
          "defaults": {
            "color": {
              "mode": "thresholds"
            },
            "thresholds": {
              "mode": "absolute",
              "steps": [
                {"color": "green", "value": null},
                {"color": "yellow", "value": 1},
                {"color": "red", "value": 10}
              ]
            }
          }
        }
      },
      {
        "id": 4,
        "title": "Database Queries",
        "type": "graph",
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16},
        "targets": [{
          "expr": "rate(db_queries_total[5m])",
          "legendFormat": "Queries/sec",
          "refId": "A"
        }]
      },
      {
        "id": 5,
        "title": "HTTP Requests",
        "type": "graph",
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 16},
        "targets": [{
          "expr": "rate(http_requests_total[5m])",
          "legendFormat": "{{endpoint}}",
          "refId": "A"
        }]
      },
      {
        "id": 6,
        "title": "Prediction Latency",
        "type": "stat",
        "gridPos": {"h": 8, "w": 8, "x": 0, "y": 24},
        "targets": [{
          "expr": "histogram_quantile(0.95, rate(ml_prediction_duration_seconds_bucket[5m]))",
          "legendFormat": "P95 Latency",
          "refId": "A"
        }],
        "fieldConfig": {
          "defaults": {
            "unit": "s",
            "decimals": 3
          }
        }
      },
      {
        "id": 7,
        "title": "Database Latency",
        "type": "stat",
        "gridPos": {"h": 8, "w": 8, "x": 8, "y": 24},
        "targets": [{
          "expr": "histogram_quantile(0.95, rate(db_query_duration_seconds_bucket[5m]))",
          "legendFormat": "P95 DB Latency",
          "refId": "A"
        }],
        "fieldConfig": {
          "defaults": {
            "unit": "s",
            "decimals": 3
          }
        }
      },
      {
        "id": 8,
        "title": "Total Predictions",
        "type": "stat",
        "gridPos": {"h": 8, "w": 8, "x": 16, "y": 24},
        "targets": [{
          "expr": "ml_predictions_total",
          "legendFormat": "Total",
          "refId": "A"
        }],
        "fieldConfig": {
          "defaults": {
            "unit": "none"
          }
        }
      }
    ],
    "time": {
      "from": "now-1h",
      "to": "now"
    },
    "refresh": "10s"
  },
  "overwrite": true
}'

# Отправляем дашборд в Grafana
DASHBOARD_RESPONSE=$(curl -s -X POST \
  http://admin:admin@localhost:3000/api/dashboards/db \
  -H "Content-Type: application/json" \
  -d "$DASHBOARD_JSON")

if echo "$DASHBOARD_RESPONSE" | grep -q '"slug"'; then
    echo "✅ Dashboard created successfully!"
    DASHBOARD_URL=$(echo "$DASHBOARD_RESPONSE" | grep -o '"url":"[^"]*"' | cut -d'"' -f4)
    echo "🌐 Dashboard URL: http://localhost:3000$DASHBOARD_URL"
else
    echo "⚠️ Failed to create dashboard. Response:"
    echo "$DASHBOARD_RESPONSE"
fi

echo ""
echo "🎉 Grafana setup complete!"
echo ""
echo "📊 Access:"
echo "   URL: http://localhost:3000"
echo "   Login: admin"
echo "   Password: admin"
echo ""
echo "🔧 Datasource: ML-Prometheus"
echo "📈 Dashboard: ML Platform Monitoring"
