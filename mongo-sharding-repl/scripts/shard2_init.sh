#!/bin/bash

until mongosh --host shard2_1:27019 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

until mongosh --host shard2_2:27019 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

mongosh --host shard2_1:27019 <<EOF
rs.initiate({
  _id: "shard2",
  members: [
    { _id: 0, host: "shard2_1:27019", priority: 2 },
    { _id: 1, host: "shard2_2:27019", priority: 1 }
  ]
});
EOF
