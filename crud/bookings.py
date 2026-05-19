from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.booking import Booking, BookingStatus
from schemas.booking import BookingCreate
import uuid
from datetime import datetime

async def create_booking(db: AsyncSession, booking: BookingCreate, user_id: int):
    db_booking = Booking(
        booking_id=str(uuid.uuid4()),
        reason=booking.reason,
        time=booking.time,
        note=booking.note,
        user_id=user_id,
        status=BookingStatus.Scheduled
    )
    db.add(db_booking)
    await db.commit()
    await db.refresh(db_booking)
    return db_booking

async def get_bookings(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 10, status: BookingStatus = None, start_date: datetime = None, end_date: datetime = None):
    query = select(Booking).filter(Booking.user_id == user_id)
    if status:
        query = query.filter(Booking.status == status)
    if start_date:
        query = query.filter(Booking.time >= start_date)
    if end_date:
        query = query.filter(Booking.time <= end_date)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_booking_by_id(db: AsyncSession, booking_id: str):
    result = await db.execute(select(Booking).filter(Booking.booking_id == booking_id))
    return result.scalars().first()

async def update_booking_time(db: AsyncSession, db_booking: Booking, new_time: datetime):
    db_booking.time = new_time
    db.add(db_booking)
    await db.commit()
    await db.refresh(db_booking)
    return db_booking

async def cancel_booking(db: AsyncSession, db_booking: Booking):
    db_booking.status = BookingStatus.Canceled
    db.add(db_booking)
    await db.commit()
    await db.refresh(db_booking)
    return db_booking
