#!/bin/bash

until redis-cli -h redis_1 -p 6379 ping > /dev/null 2>&1; do
  sleep 2
done

until redis-cli -h redis_2 -p 6379 ping > /dev/null 2>&1; do
  sleep 2
done

until redis-cli -h redis_3 -p 6379 ping > /dev/null 2>&1; do
  sleep 2
done

until redis-cli -h redis_4 -p 6379 ping > /dev/null 2>&1; do
  sleep 2
done

until redis-cli -h redis_5 -p 6379 ping > /dev/null 2>&1; do
  sleep 2
done

until redis-cli -h redis_6 -p 6379 ping > /dev/null 2>&1; do
  sleep 2
done

echo "yes" | redis-cli --cluster create \
  173.17.0.11:6379 \
  173.17.0.12:6379 \
  173.17.0.13:6379 \
  173.17.0.14:6379 \
  173.17.0.15:6379 \
  173.17.0.16:6379 \
  --cluster-replicas 1

