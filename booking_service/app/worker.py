import asyncio
import json
import os
from datetime import datetime
from aiokafka import AIOKafkaConsumer
from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from .db import SessionLocal
from .models import Booking, BookingStatus

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC_BOOKING_CREATED = os.getenv("KAFKA_TOPIC_BOOKING_CREATED", "booking_created")


async def handle_booking_created(message: dict, db: Session) -> None:
    booking_id = int(message["booking_id"])  # required

    
    booking = db.get(Booking, booking_id)
    if booking is None:
        return
    booking.status = BookingStatus.CHECKING_AVAILABILITY
    booking.updated_at = datetime.utcnow()
    db.add(booking)
    db.commit()

    
    conflict_stmt = select(Booking).where(
        and_(
            Booking.restaurant_id == booking.restaurant_id,
            Booking.start_time == booking.start_time,
            Booking.status == BookingStatus.CONFIRMED,
        )
    )
    conflict = db.execute(conflict_stmt).scalar_one_or_none()

    if conflict:
        booking.status = BookingStatus.REJECTED
    else:
        booking.status = BookingStatus.CONFIRMED
    booking.updated_at = datetime.utcnow()
    db.add(booking)
    db.commit()


async def consume() -> None:
    consumer = AIOKafkaConsumer(
        TOPIC_BOOKING_CREATED,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        enable_auto_commit=True,
        auto_offset_reset="earliest",
        group_id="booking_service_group",
    )
    await consumer.start()
    try:
        async for msg in consumer:
            payload = msg.value
            with SessionLocal() as db:
                await handle_booking_created(payload, db)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(consume())


