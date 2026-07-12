import time
from redis import Redis


VELOCITY_WINDOW = 3600   # 1 hour in seconds


def record_and_get_velocity(r: Redis, user_id: str) -> int:
    """
    Sliding window counter using Redis sorted set.
    Key: velocity:{user_id}
    Score: unix timestamp
    Returns: count of transactions in last hour
    """
    key = f"velocity:{user_id}"
    now = time.time()
    cutoff = now - VELOCITY_WINDOW

    pipe = r.pipeline()
    pipe.zremrangebyscore(key, 0, cutoff)        # remove old entries
    pipe.zadd(key, {str(now): now})              # add current timestamp
    pipe.expire(key, VELOCITY_WINDOW)            # auto-expire key
    pipe.zcard(key)                              # count in window
    results = pipe.execute()

    return int(results[3])
