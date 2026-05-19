from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from models.booking import BookingStatus

class BookingBase(BaseModel):
    reason: str
    time: datetime
    note: Optional[str] = None

class BookingCreate(BookingBase):
    pass

class BookingUpdate(BaseModel):
    time: datetime

class BookingResponse(BookingBase):
    id: int
    booking_id: str
    user_id: int
    status: BookingStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
