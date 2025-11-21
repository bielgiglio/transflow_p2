import os
import asyncio
import json
import logging
from aio_pika import connect_robust, IncomingMessage, ExchangeType
from src.database.mongo_client import get_db
from src.database import redis_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("consumer")

RABBIT_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
RABBIT_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBIT_USER = os.getenv("RABBITMQ_USER", "guest")
RABBIT_PASS = os.getenv("RABBITMQ_PASS", "guest")
EXCHANGE = os.getenv("EXCHANGE_NAME", "transflow_exchange")
QUEUE = os.getenv("QUEUE_NAME", "corridas_queue")
ROUTING_KEY = os.getenv("ROUTING_KEY", "corrida_finalizada")


async def handle_message(message: IncomingMessage):
    try:
        async with message.process(ignore_processed=True):
            body = message.body
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception as e:
                logger.exception("Failed to decode message body; rejecting. Body=%s", body)
                await message.nack(requeue=False)
                return

            cid = data.get("id_corrida")
            logger.info("received message id: %s", cid)

            try:
                motorista = data["motorista"]["nome"]
                valor = float(data["valor_corrida"])
            except Exception:
                logger.exception("Malformed message payload; nack & requeue")
                await message.nack(requeue=True)
                return

            r = redis_client.get_redis()
            key = f"saldo:{motorista.lower()}"

            try:
                new_val = await r.incrbyfloat(key, valor)
                logger.info("saldo updated for %s: new=%s", motorista, new_val)
            except Exception:
                logger.exception("Redis incrbyfloat error; nack & requeue")
                try:
                    await message.nack(requeue=True)
                except Exception:
                    logger.exception("Failed to nack after redis error")
                return

            try:
                db = get_db()
                coll = db["corridas"]
                await coll.update_one({"id_corrida": cid}, {"$set": data}, upsert=True)
                logger.info("persisted corrida %s", cid)
            except Exception:
                logger.exception("MongoDB upsert error; nack & requeue")
                try:
                    await message.nack(requeue=True)
                except Exception:
                    logger.exception("Failed to nack after mongo error")
                return

    except Exception:
        logger.exception("Unexpected error processing message")
        try:
            await message.nack(requeue=True)
        except Exception:
            logger.exception("Failed to nack in outer exception")


async def main():
    url = f"amqp://{RABBIT_USER}:{RABBIT_PASS}@{RABBIT_HOST}:{RABBIT_PORT}/"
    connection = await connect_robust(url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    logger.info("connected to rabbitmq, qos set to 1")

    exchange = await channel.declare_exchange(EXCHANGE, ExchangeType.DIRECT, durable=True)
    queue = await channel.declare_queue(QUEUE, durable=True)
    await queue.bind(exchange, routing_key=ROUTING_KEY)
    logger.info("bound queue %s -> exchange %s with key %s", QUEUE, EXCHANGE, ROUTING_KEY)

    await queue.consume(handle_message, no_ack=False)
    logger.info("Waiting messages...")
    await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("consumer stopped by user")
    except Exception:
        logger.exception("consumer crashed")
