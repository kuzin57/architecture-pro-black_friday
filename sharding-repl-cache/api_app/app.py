import json
import logging
import os
import time
from typing import List, Optional

import motor.motor_asyncio
from bson import ObjectId
from fastapi import Body, FastAPI, HTTPException, status
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.backends import Backend
from fastapi_cache.decorator import cache
from logmiddleware import RouterLoggingMiddleware, logging_config
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.functional_validators import BeforeValidator
from pymongo import errors
from redis import asyncio as aioredis
from redis.asyncio.cluster import RedisCluster
from redis.cluster import ClusterNode
from redis.cluster import ClusterNode
from typing_extensions import Annotated


class RedisClusterBackend(Backend):
    def __init__(self, redis_cluster: RedisCluster):
        self.redis = redis_cluster

    async def get_with_ttl(self, key: str) -> tuple[int, Optional[str]]:
        logger.info(f"Getting value from Redis Cluster with key: {key}")
        try:
            value = await self.redis.get(key)
            if value is None:
                return -1, None
            
            # Get TTL
            ttl = await self.redis.ttl(key)
            return ttl, value
        except Exception as e:
            logger.error(f"Error getting value from Redis Cluster with key: {key}, error: {e}", exc_info=True)
            return -1, None

    async def get(self, key: str) -> Optional[str]:
        logger.info(f"Getting value from Redis Cluster with key: {key}")
        try:
            return await self.redis.get(key)
        except Exception:
            return None

    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        logger.info(f"Setting value in Redis Cluster with key: {key}, value: {value}, ttl: {ttl}")
        try:
            if ttl:
                await self.redis.setex(key, ttl, value)
            else:
                await self.redis.set(key, value)
        except Exception:
            pass

    async def clear(self, namespace: Optional[str] = None, key: Optional[str] = None) -> int:
        logger.info(f"Clearing keys in Redis Cluster with namespace: {namespace}, key: {key}")
        if namespace:
            pattern = f"{namespace}:*"
        elif key:
            pattern = key
        else:
            pattern = "*"
        
        deleted = 0
        try:
            async for key in self.redis.scan_iter(match=pattern):
                await self.redis.delete(key)
                deleted += 1
        except Exception:
            pass
        
        return deleted


# Configure JSON logging
logging.config.dictConfig(logging_config)
logger = logging.getLogger(__name__)

logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(
        '{"asctime": "%(asctime)s", "process": %(process)d, "levelname": "%(levelname)s", "message": "%(message)s"}'
    ))
    logger.addHandler(handler)

root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
if not root_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(
        '{"asctime": "%(asctime)s", "process": %(process)d, "levelname": "%(levelname)s", "message": "%(message)s"}'
    ))
    root_logger.addHandler(handler)

app = FastAPI()
app.add_middleware(
    RouterLoggingMiddleware,
    logger=logger,
)

DATABASE_URL = os.environ["MONGODB_URL"]
DATABASE_NAME = os.environ["MONGODB_DATABASE_NAME"]
REDIS_URL = os.getenv("REDIS_URL", None)


client = motor.motor_asyncio.AsyncIOMotorClient(DATABASE_URL)
db = client[DATABASE_NAME]


# Represents an ObjectId field in the database.
# It will be represented as a `str` on the model so that it can be serialized to JSON.
PyObjectId = Annotated[str, BeforeValidator(str)]


@app.on_event("startup")
async def startup():
    logger.info("Starting up application...")
    if REDIS_URL:
        try:
            # Format: redis://host1:port1,host2:port2,host3:port3
            if ',' in REDIS_URL:
                url_parts = REDIS_URL.replace("redis://", "").split(',')
                startup_nodes = []
                for host_port in url_parts:
                    if ':' in host_port:
                        host, port = host_port.split(':')
                        startup_nodes.append(ClusterNode(host, int(port)))
                
                if startup_nodes:
                    redis = RedisCluster(
                        startup_nodes=startup_nodes,
                        decode_responses=True,
                    )
                    FastAPICache.init(RedisClusterBackend(redis), prefix="api:cache")
                    logger.info(f"FastAPICache initialized with Redis Cluster: {startup_nodes}")
                    logger.info(f"Cache prefix: api:cache - keys will be stored with this prefix")
                else:
                    logger.error("No valid Redis Cluster nodes found in REDIS_URL")
            else:
                redis = aioredis.from_url(REDIS_URL, encoding="utf8", decode_responses=True)
                FastAPICache.init(RedisBackend(redis), prefix="api:cache")
                logger.info(f"FastAPICache initialized with Redis: {REDIS_URL}")
        except Exception as e:
            logger.error(f"Error initializing FastAPICache: {e}", exc_info=True)
            # Continue without cache
    else:
        logger.info("REDIS_URL not set, caching is disabled.")


class UserModel(BaseModel):
    """
    Container for a single user record.
    """

    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    age: int = Field(...)
    name: str = Field(...)


class UserCollection(BaseModel):
    """
    A container holding a list of `UserModel` instances.
    """

    users: List[UserModel]


@app.get("/")
async def root():
    collection_names = await db.list_collection_names()
    collections = {}
    for collection_name in collection_names:
        collection = db.get_collection(collection_name)
        collections[collection_name] = {
            "documents_count": await collection.count_documents({})
        }
    try:
        replica_status = await client.admin.command("replSetGetStatus")
        replica_status = json.dumps(replica_status, indent=2, default=str)
    except errors.OperationFailure:
        replica_status = "No Replicas"

    topology_description = client.topology_description
    read_preference = client.client_options.read_preference
    topology_type = topology_description.topology_type_name
    replicaset_name = topology_description.replica_set_name

    shards = None
    if topology_type == "Sharded":
        shards_list = await client.admin.command("listShards")
        shards = {}
        for shard in shards_list.get("shards", {}):
            shards[shard["_id"]] = shard["host"]

    cache_enabled = False
    if REDIS_URL:
        cache_enabled = FastAPICache.get_enable()

    return {
        "mongo_topology_type": topology_type,
        "mongo_replicaset_name": replicaset_name,
        "mongo_db": DATABASE_NAME,
        "read_preference": str(read_preference),
        "mongo_nodes": client.nodes,
        "mongo_primary_host": client.primary,
        "mongo_secondary_hosts": client.secondaries,
        "mongo_is_primary": client.is_primary,
        "mongo_is_mongos": client.is_mongos,
        "collections": collections,
        "shards": shards,
        "cache_enabled": cache_enabled,
        "status": "OK",
    }


@app.get("/{collection_name}/count")
async def collection_count(collection_name: str):
    collection = db.get_collection(collection_name)
    items_count = await collection.count_documents({})
    # status = await client.admin.command('replSetGetStatus')
    # import ipdb; ipdb.set_trace()
    return {"status": "OK", "mongo_db": DATABASE_NAME, "items_count": items_count}


@app.get(
    "/{collection_name}/users",
    response_description="List all users",
    response_model=UserCollection,
    response_model_by_alias=False,
)
@cache(expire=60 * 1)
async def list_users(collection_name: str):
    """
    List all of the user data in the database.
    The response is unpaginated and limited to 1000 results.
    """
    time.sleep(1)
    collection = db.get_collection(collection_name)
    return UserCollection(users=await collection.find().to_list(1000))


@app.get(
    "/{collection_name}/users/{name}",
    response_description="Get a single user",
    response_model=UserModel,
    response_model_by_alias=False,
)
@cache(expire=60 * 1)
async def show_user(collection_name: str, name: str):
    """
    Get the record for a specific user, looked up by `name`.
    """

    collection = db.get_collection(collection_name)
    if (user := await collection.find_one({"name": name})) is not None:
        # Convert MongoDB document to Pydantic model for proper serialization
        return UserModel(**user)

    raise HTTPException(status_code=404, detail=f"User {name} not found")


@app.post(
    "/{collection_name}/users",
    response_description="Add new user",
    response_model=UserModel,
    status_code=status.HTTP_201_CREATED,
    response_model_by_alias=False,
)
async def create_user(collection_name: str, user: UserModel = Body(...)):
    """
    Insert a new user record.

    A unique `id` will be created and provided in the response.
    """
    collection = db.get_collection(collection_name)
    new_user = await collection.insert_one(
        user.model_dump(by_alias=True, exclude=["id"])
    )
    created_user = await collection.find_one({"_id": new_user.inserted_id})
    # Convert MongoDB document to Pydantic model for proper serialization
    return UserModel(**created_user)
