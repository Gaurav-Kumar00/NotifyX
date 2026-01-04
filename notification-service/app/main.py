import asyncio
from contextlib import asynccontextmanager

from aiokafka import AIOKafkaProducer
from fastapi import FastAPI

from app.api.routes.notifications import router as notifications_router
from app.config import Settings, get_settings
from app.database import close_client, ensure_indexes, get_database
from app.messaging.events import KafkaEventPublisher
from app.messaging.kafka_consumer import run_consumer
from app.repositories.notification_repository import NotificationRepository
from app.services.notification_service import NotificationService


def _kafka_auth_kwargs(settings: Settings) -> dict:
    return {
        "security_protocol": "SASL_SSL",
        "sasl_mechanism": "SCRAM-SHA-256",
        "sasl_plain_username": settings.kafka_username,
        "sasl_plain_password": settings.kafka_password,
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    database = get_database()
    await ensure_indexes(database)

    producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_broker, **_kafka_auth_kwargs(settings))
    await producer.start()

    repository = NotificationRepository(database)
    publisher = KafkaEventPublisher(producer)
    service = NotificationService(repository, publisher, settings.kafka_process_topic)
    app.state.notification_service = service

    consumer_task = asyncio.create_task(run_consumer(settings, service))

    try:
        yield
    finally:
        consumer_task.cancel()
        try:
            await consumer_task
        except asyncio.CancelledError:
            pass
        await producer.stop()
        await close_client()


app = FastAPI(title="NotifyX Notification Service", lifespan=lifespan)
app.include_router(notifications_router)
