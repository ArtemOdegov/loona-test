from datetime import datetime
from enum import Enum
from sqlalchemy import Integer, String, DateTime, Enum as PgEnum
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class BookingStatus(str, Enum):
    CREATED = "CREATED"
    CHECKING_AVAILABILITY = "CHECKING_AVAILABILITY"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    restaurant_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=False), index=True, nullable=False)
    guest_count: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[BookingStatus] = mapped_column(PgEnum(BookingStatus, name="booking_status"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, default=datetime.utcnow)


