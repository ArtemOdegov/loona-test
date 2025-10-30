import json
import os
import asyncio
from aiokafka import AIOKafkaProducer

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC_BOOKING_CREATED = os.getenv("KAFKA_TOPIC_BOOKING_CREATED", "booking_created")


class KafkaProducerWrapper:
    def __init__(self) -> None:
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        if self._producer is None:
            self._producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS, value_serializer=lambda v: json.dumps(v).encode("utf-8"))
            await self._producer.start()

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()
            self._producer = None

    async def send_booking_created(self, payload: dict) -> None:
        if self._producer is None:
            await self.start()
        assert self._producer is not None
        await self._producer.send_and_wait(TOPIC_BOOKING_CREATED, payload)


producer = KafkaProducerWrapper()


def run_async(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


