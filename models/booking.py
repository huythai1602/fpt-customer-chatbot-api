from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from db import Base

class BookingStatus(str, enum.Enum):
    Scheduled = "Scheduled"
    Finished = "Finished"
    Canceled = "Canceled"

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    booking_id = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    reason = Column(String, nullable=False)
    time = Column(DateTime, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    note = Column(Text, nullable=True)
    status = Column(Enum(BookingStatus), default=BookingStatus.Scheduled)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="bookings")
