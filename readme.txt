Быстрый старт

# 1. Дайте права на выполнение скриптов

chmod +x *.sh

# 2. Запустите платформу
./start.sh

# 3. Проверьте работу
./run.sh test

# 4. Остановка платформы:
./stop.sh


Проверка успешного запуска:

# Все сервисы должны быть запущены
docker ps

# Health checks должны возвращать "healthy"
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health







Основные скрипты:

Запуск всей платформы -	./start.sh
Остановка платформы -	./stop.sh
Универсальный интерфейс управления -	./run.sh [команда]
Полное тестирование -	./test_final_no_jq.sh
Cкрипт предсказаний -	./ml_predict.sh 75.5 3 8 center
Интерактивная демонстрация -	./demo.sh




Единый интерфейс управления (run.sh):

./run.sh start      # Запуск платформы
./run.sh stop       # Остановка платформы
./run.sh restart    # Перезапуск
./run.sh test       # Запуск тестов
./run.sh demo       # Запуск демо
./run.sh logs       # Просмотр логов
./run.sh status     # Статус сервисов
./run.sh predict    # Сделать предсказание
./run.sh help       # Справка по командам




Работа с Docker 
# Просмотр запущенных контейнеров
docker ps

# Просмотр логов
docker-compose -f docker-compose.simple.yml logs -f

# Очистка системы
docker system prune -af

# Проверка сети
docker network inspect ml-platform_ml_network





Проверка сервисов:

# Проверка метрик
curl http://localhost:8000/metrics | head -10

# Проверка базы данных
docker exec ml_postgres psql -U ml_user -d ml_database -c "SELECT COUNT(*) FROM predictions;"

# Проверка Redis
docker exec ml_redis redis-cli ping






Проверка сервисов:

# Проверка метрик
curl http://localhost:8000/metrics | head -10

# Проверка базы данных
docker exec ml_postgres psql -U ml_user -d ml_database -c "SELECT COUNT(*) FROM predictions;"

# Проверка Redis
docker exec ml_redis redis-cli ping





Быстрые команды для проверки:

# 1. Запуск и проверка (полный цикл)
./start.sh && sleep 20 && ./run.sh test

# 2. Демонстрация работы
./demo.sh

# 3. Мониторинг в реальном времени
./simple_monitor.sh






Автоматические тесты:


# Полный тест платформы
./test_final_no_jq.sh

# Быстрая проверка
./run.sh test




Ручное тестирование:

# Проверка всех сервисов
for port in 8000 8001 8002; do
  echo "Port $port: $(curl -s http://localhost:$port/health)"
done


# Тестовое предсказание
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"area": 65.5, "rooms": 2, "floor": 5, "district": "test"}'


Нагрузочное тестирование:

# 5 параллельных запросов
for i in {1..5}; do
  curl -X POST http://localhost:8000/predict \
    -H "Content-Type: application/json" \
    -d "{\"area\": $((50 + i * 10)).0, \"rooms\": $i, \"floor\": $i, \"district\": \"load_test_$i\"}" &
done
wait












Swagger UI документация:

    API Gateway: http://localhost:8000/docs

    ML Inference: http://localhost:8001/docs

    Data Storage: http://localhost:8002/docs



Мониторинг


Prometheus:

    URL: http://localhost:9090

    Targets: http://localhost:9090/targets 

    Graph: http://localhost:9090/graph 

Grafana:

    URL: http://localhost:3000

    Логин: admin

    Пароль: admin







