#!/bin/bash

###
# Инициализируем бд
###

docker-compose exec -T mongos_router mongosh --host mongos_router:27020 <<EOF
use somedb;
for(var i = 0; i < 10000; i++) db.helloDoc.insertOne({age:i, name:"ly"+i});
EOF
