import asyncio
import json
import os
from uuid import uuid4

from aiokafka import AIOKafkaProducer
from dotenv import load_dotenv

load_dotenv()

KAFKA_BROKER = os.environ.get("KAFKA_BROKER", "giving-troll-9458-us1-kafka.upstash.io:9092")
KAFKA_USERNAME = os.environ.get("KAFKA_USERNAME", "user")
KAFKA_PASSWORD = os.environ.get("KAFKA_PASSWORD", "mypass")
TOPIC = os.environ.get("KAFKA_INGEST_TOPIC", "notifications.send-notification")


async def main() -> None:
    producer = AIOKafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        security_protocol="SASL_SSL",
        sasl_mechanism="SCRAM-SHA-256",
        sasl_plain_username=KAFKA_USERNAME,
        sasl_plain_password=KAFKA_PASSWORD,
    )

    await producer.start()
    try:
        message = {
            "content": "New notification message!",
            "category": "social",
            "recipient_id": str(uuid4()),
        }
        await producer.send_and_wait(TOPIC, json.dumps(message).encode("utf-8"))
    finally:
        await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
