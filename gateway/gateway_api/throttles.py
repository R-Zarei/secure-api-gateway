from functools import lru_cache
from uuid import uuid4
import redis
from redis.exceptions import RedisError
from django.conf import settings
from rest_framework.exceptions import APIException
from rest_framework.throttling import BaseThrottle


RATE_LIMIT_SCRIPT = """
local key = KEYS[1]

local window = tonumber(ARGV[1])
local limit = tonumber(ARGV[2])
local member = ARGV[3]

local time = redis.call('TIME')
local now = tonumber(time[1]) * 1000
            + math.floor(tonumber(time[2]) / 1000)

local cutoff = now - window

redis.call('ZREMRANGEBYSCORE', key, '-inf', '(' .. cutoff)

local count = redis.call('ZCARD', key)

if count < limit then
    redis.call('ZADD', key, now, member)
    redis.call('PEXPIRE', key, window)

    return {1, 0}
end

local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')

local retry_after = math.ceil(
    (tonumber(oldest[2]) + window - now) / 1000
)

if retry_after < 1 then
    retry_after = 1
end

return {0, retry_after}
"""


class RedisUnavailable(APIException):
    status_code = 503
    default_detail = "Rate limiting service is unavailable."
    default_code = "redis_unavailable"


@lru_cache(maxsize=1)   # Cache function return-value and reuse that to other function call.
def get_redis_client():
    return redis.Redis.from_url(
        settings.REDIS_URL,
        socket_connect_timeout=1,
        socket_timeout=1,
        decode_responses=True,
    )


class UserServiceRateThrottle(BaseThrottle):

    rate = 30
    window = 60

    def __init__(self):
        self.wait_seconds = None

    def allow_request(self, request, view):

        user_id = request.user.pk

        service = getattr(view, "rate_limit_service", None)

        if not service:
            raise RuntimeError(
                "rate_limit_service is not configured for this view."
            )

        key = f"rate_limit:{user_id}:{service}"

        try:
            result = get_redis_client().eval(
                RATE_LIMIT_SCRIPT,
                1,
                key,
                self.window * 1000,
                self.rate,
                uuid4().hex,
            )

        except RedisError as exc:
            raise RedisUnavailable() from exc

        allowed = int(result[0])    # rate-limit status True(1) or False(1)
        retry_after = int(result[1])    # left time to end of rate-limit

        if allowed:
            return True

        self.wait_seconds = retry_after
        return False

    def wait(self):
        return self.wait_seconds