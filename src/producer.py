import os
import json
import asyncio
from aio_pika import connect_robust, Message, ExchangeType

RABBIT_HOST = os.getenv('RABBITMQ_HOST','rabbitmq')
RABBIT_PORT = int(os.getenv('RABBITMQ_PORT',5672))
RABBIT_USER = os.getenv('RABBITMQ_USER','guest')
RABBIT_PASS = os.getenv('RABBITMQ_PASS','guest')
EXCHANGE = os.getenv('EXCHANGE_NAME','transflow_exchange')
ROUTING_KEY = os.getenv('ROUTING_KEY','corrida_finalizada')

_connection = None
_channel = None

async def get_channel():
    global _connection, _channel
    if _channel is None:
        url = f"amqp://{RABBIT_USER}:{RABBIT_PASS}@{RABBIT_HOST}:{RABBIT_PORT}/"
        _connection = await connect_robust(url)
        _channel = await _connection.channel()
        await _channel.declare_exchange(EXCHANGE, ExchangeType.DIRECT, durable=True)
    return _channel

async def publish_corrida(corrida: dict):
    channel = await get_channel()
    exchange = await channel.get_exchange(EXCHANGE)
    body = json.dumps(corrida).encode('utf-8')
    await exchange.publish(Message(body), routing_key=ROUTING_KEY)

async def close():
    global _connection
    if _connection:
        await _connection.close()
