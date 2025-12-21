#!/bin/bash

echo "ОСТОРОЖНО: Этот скрипт удалит все данные MongoDB!"
echo "Остановите контейнеры перед выполнением: docker compose down"
read -p "Продолжить? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Отменено"
    exit 1
fi

echo "Удаляю volumes..."
docker volume rm sharding-repl-cache_config-1-data 2>/dev/null || echo "config-1-data volume не найден"
docker volume rm sharding-repl-cache_config-2-data 2>/dev/null || echo "config-2-data volume не найден"
docker volume rm sharding-repl-cache_shard1-1-data 2>/dev/null || echo "shard1-data volume не найден"
docker volume rm sharding-repl-cache_shard1-2-data 2>/dev/null || echo "shard1-2-data volume не найден"
docker volume rm sharding-repl-cache_shard2-1-data 2>/dev/null || echo "shard2-1-data volume не найден"
docker volume rm sharding-repl-cache_shard2-2-data 2>/dev/null || echo "shard2-2-data volume не найден"
docker volume rm sharding-repl-cache_mongodb1_data_container 2>/dev/null || echo "mongodb1_data_container volume не найден"
docker volume rm sharding-repl-cache_redis_1_data 2>/dev/null || echo "redis_1_data volume не найден"
docker volume rm sharding-repl-cache_redis_2_data 2>/dev/null || echo "redis_2_data volume не найден"
docker volume rm sharding-repl-cache_redis_3_data 2>/dev/null || echo "redis_3_data volume не найден"
docker volume rm sharding-repl-cache_redis_4_data 2>/dev/null || echo "redis_4_data volume не найден"
docker volume rm sharding-repl-cache_redis_5_data 2>/dev/null || echo "redis_5_data volume не найден"
docker volume rm sharding-repl-cache_redis_6_data 2>/dev/null || echo "redis_6_data volume не найден"

echo "Volumes очищены. Теперь можно запустить: docker compose up -d"
