import redis
from redis.backoff import NoBackoff
from redis.retry import Retry


VISITS_KEY = "fastapi_first:catalog_visits"

redis_client = redis.Redis(
    host="127.0.0.1",
    port=6379,
    socket_connect_timeout=1,
    socket_timeout=1,
    retry=Retry(NoBackoff(), 0),
)


def record_visit() -> bool:
    try:
        redis_client.incr(VISITS_KEY)
    except redis.RedisError:
        return False
    return True


def get_visit_count() -> int | None:
    try:
        return int(redis_client.get(VISITS_KEY) or 0)
    except (redis.RedisError, ValueError):
        return None
