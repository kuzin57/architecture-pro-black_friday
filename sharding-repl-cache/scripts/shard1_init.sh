#!/bin/bash

until mongosh --host shard1_1:27018 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

until mongosh --host shard1_2:27018 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

mongosh --host shard1_1:27018 <<EOF
rs.initiate({
  _id: "shard1",
  members: [
    { _id: 0, host: "shard1_1:27018", priority: 2 },
    { _id: 1, host: "shard1_2:27018", priority: 1 }
  ]
});
EOF
