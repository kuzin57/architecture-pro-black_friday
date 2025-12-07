#!/bin/bash

until mongosh --host mongos_router:27020 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

until mongosh --host mongos_router_2:27020 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

mongosh --host mongos_router:27020 <<EOF
    sh.addShard( "shard1/shard1_1:27018,shard1_2:27018");
    sh.addShard( "shard2/shard2_1:27019,shard2_2:27019");
    sh.enableSharding("somedb");
    sh.shardCollection("somedb.helloDoc", { "name" : "hashed" } );    
EOF

mongosh --host mongos_router_2:27020 <<EOF
    sh.addShard( "shard1/shard1_1:27018,shard1_2:27018");
    sh.addShard( "shard2/shard2_1:27019,shard2_2:27019");
    sh.enableSharding("somedb");
    sh.shardCollection("somedb.helloDoc", { "name" : "hashed" } );
EOF