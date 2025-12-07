#!/bin/bash

echo "ОСТОРОЖНО: Этот скрипт удалит все данные MongoDB!"
echo "Остановите контейнеры перед выполнением: docker compose down"
read -p "Продолжить? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Отменено"
    exit 1
fi

echo "Удаляю volumes..."
docker volume rm mongo-sharding-repl_config-1-data 2>/dev/null || echo "config-1-data volume не найден"
docker volume rm mongo-sharding-repl_config-2-data 2>/dev/null || echo "config-2-data volume не найден"
docker volume rm mongo-sharding-repl_shard1-1-data 2>/dev/null || echo "shard1-data volume не найден"
docker volume rm mongo-sharding-repl_shard1-2-data 2>/dev/null || echo "shard1-2-data volume не найден"
docker volume rm mongo-sharding-repl_shard2-1-data 2>/dev/null || echo "shard2-1-data volume не найден"
docker volume rm mongo-sharding-repl_shard2-2-data 2>/dev/null || echo "shard2-2-data volume не найден"
docker volume rm mongo-sharding-repl_mongodb1_data_container 2>/dev/null || echo "mongodb1_data_container volume не найден"

echo "Volumes очищены. Теперь можно запустить: docker compose up -d"
