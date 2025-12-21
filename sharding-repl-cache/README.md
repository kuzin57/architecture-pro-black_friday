# pymongo-api

## Как запустить

Запускаем mongodb и приложение

```shell
docker compose up -d
```

Все шарды создадутся автоматически.

Заполняем mongodb данными (10к документов)

```shell
./scripts/mongo-init.sh
```

ВАЖНО: надо немного подождать, пока все данные вставятся.
Вывод примерно такой:
```
Current Mongosh Log ID:	6935747bbc1269cea19dc29c
Connecting to:		mongodb://mongos_router:27020/?directConnection=true&appName=mongosh+2.5.9
Using MongoDB:		8.2.2
Using Mongosh:		2.5.9

For mongosh info see: https://www.mongodb.com/docs/mongodb-shell/


To help improve our products, anonymous usage data is collected and sent to MongoDB periodically (https://www.mongodb.com/legal/privacy-policy).
You can opt-out by running the disableTelemetry() command.

------
   The server generated these startup warnings when booting
   2025-12-07T12:34:42.093+00:00: Access control is not enabled for the database. Read and write access to data and configuration is unrestricted
------

[direct: mongos] test> switched to db somedb
[direct: mongos] somedb> {
  acknowledged: true,
  insertedId: ObjectId('69357480bc1269cea19dc684')
}
[direct: mongos] somedb>
```

## Как проверить

### Если вы запускаете проект на локальной машине

Откройте в браузере http://localhost:8080

### Если вы запускаете проект на предоставленной виртуальной машине

Узнать белый ip виртуальной машины

```shell
curl --silent http://ifconfig.me
```

Откройте в браузере http://<ip виртуальной машины>:8080

## Доступные эндпоинты

Список доступных эндпоинтов, swagger http://<ip виртуальной машины>:8080/docs