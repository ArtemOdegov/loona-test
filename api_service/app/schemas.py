from datetime import datetime
from pydantic import BaseModel, Field
from .models import BookingStatus


class BookingCreate(BaseModel):
    restaurant_id: int = Field(..., ge=1)
    start_time: datetime
    guest_count: int = Field(..., ge=1)


class BookingOut(BaseModel):
    id: int
    restaurant_id: int
    start_time: datetime
    guest_count: int
    status: BookingStatus

    class Config:
        from_attributes = True


