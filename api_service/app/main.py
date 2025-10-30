from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from .db import SessionLocal, init_db
from .models import Booking, BookingStatus
from .schemas import BookingCreate, BookingOut
from .kafka import producer

app = FastAPI(title="Loona Booking API")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
async def on_startup() -> None:
    init_db()
    await producer.start()


@app.on_event("shutdown")
async def on_shutdown() -> None:
    await producer.stop()


@app.post("/bookings", response_model=BookingOut)
async def create_booking(payload: BookingCreate, db: Session = Depends(get_db)) -> BookingOut:
    booking = Booking(
        restaurant_id=payload.restaurant_id,
        start_time=payload.start_time,
        guest_count=payload.guest_count,
        status=BookingStatus.CREATED,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    await producer.send_booking_created({
        "booking_id": booking.id,
        "restaurant_id": booking.restaurant_id,
        "start_time": booking.start_time.isoformat(),
        "guest_count": booking.guest_count,
    })

    return booking


@app.get("/bookings/{booking_id}", response_model=BookingOut)
async def get_booking(booking_id: int, db: Session = Depends(get_db)) -> BookingOut:
    stmt = select(Booking).where(Booking.id == booking_id)
    booking = db.execute(stmt).scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


