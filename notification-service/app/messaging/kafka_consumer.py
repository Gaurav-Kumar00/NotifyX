import json
import logging

from aiokafka import AIOKafkaConsumer, ConsumerRecord

from app.config import Settings
from app.models.notification import NotificationCreate
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


def _kafka_auth_kwargs(settings: Settings) -> dict:
    return {
        "security_protocol": "SASL_SSL",
        "sasl_mechanism": "SCRAM-SHA-256",
        "sasl_plain_username": settings.kafka_username,
        "sasl_plain_password": settings.kafka_password,
    }


async def run_consumer(settings: Settings, service: NotificationService) -> None:
    consumer = AIOKafkaConsumer(
        settings.kafka_ingest_topic,
        settings.kafka_process_topic,
        bootstrap_servers=settings.kafka_broker,
        group_id="notification-service",
        **_kafka_auth_kwargs(settings),
    )
    await consumer.start()
    try:
        async for message in consumer:
            await _handle_message(message, service, settings)
    finally:
        await consumer.stop()


async def _handle_message(message: ConsumerRecord, service: NotificationService, settings: Settings) -> None:
    try:
        payload = json.loads(message.value.decode("utf-8"))
        if message.topic == settings.kafka_ingest_topic:
            await service.create_notification(NotificationCreate(**payload))
        elif message.topic == settings.kafka_process_topic:
            await service.process_notification(payload["notification_id"])
    except Exception:
        logger.exception("Failed to handle Kafka message from topic %s", message.topic)
