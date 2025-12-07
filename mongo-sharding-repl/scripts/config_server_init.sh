#!/bin/bash

until mongosh --host configSrv_1:27017 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

until mongosh --host configSrv_2:27017 --eval "db.adminCommand('ping')" > /dev/null 2>&1; do
  sleep 2
done

mongosh --host configSrv_1:27017 <<EOF
rs.initiate({
  _id: "config_server",
  configsvr: true,
  members: [
    { _id: 0, host: "configSrv_1:27017", priority: 2 },
    { _id: 1, host: "configSrv_2:27017", priority: 1 }
  ]
});
EOF
