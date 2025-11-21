import os
import redis.asyncio as redis

REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

_r = None

def get_redis():

    global _r
    if _r is None:
        _r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    return _r

async def incr_saldo(motorista: str, valor: float):

    r = get_redis()
    key = f"saldo:{motorista.lower()}"
    return await r.incrbyfloat(key, float(valor))

async def get_saldo(motorista: str):
    r = get_redis()
    val = await r.get(f"saldo:{motorista.lower()}")
    return float(val) if val is not None else None