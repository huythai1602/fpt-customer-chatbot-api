from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, timezone

from db import get_db
from models.user import User
from models.booking import BookingStatus
from schemas.booking import BookingCreate, BookingResponse, BookingUpdate
from crud import bookings as crud_bookings
from dependencies import get_current_user

router = APIRouter(prefix="/api/v1/bookings", tags=["bookings"])

@router.post("", response_model=BookingResponse, status_code=201)
async def create_booking(booking: BookingCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if booking.time.replace(tzinfo=timezone.utc) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Booking time must be in the future")
    return await crud_bookings.create_booking(db=db, booking=booking, user_id=current_user.id)

@router.get("", response_model=List[BookingResponse])
async def list_bookings(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    status: Optional[BookingStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await crud_bookings.get_bookings(db=db, user_id=current_user.id, skip=skip, limit=limit, status=status, start_date=start_date, end_date=end_date)

@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(booking_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    booking = await crud_bookings.get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return booking

@router.put("/{booking_id}", response_model=BookingResponse)
async def update_booking(booking_id: str, booking_update: BookingUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    booking = await crud_bookings.get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    if booking.status != BookingStatus.Scheduled:
        raise HTTPException(status_code=400, detail="Only 'Scheduled' bookings can be updated")
        
    if booking_update.time.replace(tzinfo=timezone.utc) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="New booking time must be in the future")
        
    return await crud_bookings.update_booking_time(db, booking, booking_update.time)

@router.delete("/{booking_id}", status_code=204)
async def cancel_booking(booking_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    booking = await crud_bookings.get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    await crud_bookings.cancel_booking(db, booking)
    return
