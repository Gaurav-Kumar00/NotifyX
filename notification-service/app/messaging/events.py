import json
from typing import Any, Protocol

from aiokafka import AIOKafkaProducer


class EventPublisher(Protocol):
    async def publish(self, topic: str, message: dict[str, Any]) -> None: ...


class KafkaEventPublisher:
    def __init__(self, producer: AIOKafkaProducer):
        self._producer = producer

    async def publish(self, topic: str, message: dict[str, Any]) -> None:
        await self._producer.send_and_wait(topic, json.dumps(message).encode("utf-8"))
