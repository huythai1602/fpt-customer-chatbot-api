from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from db import get_db
from models.user import User
from models.ticket import TicketStatus
from schemas.ticket import TicketCreate, TicketResponse, TicketUpdate
from crud import tickets as crud_tickets
from dependencies import get_current_user

router = APIRouter(prefix="/api/v1/tickets", tags=["tickets"])

@router.post("", response_model=TicketResponse, status_code=201)
async def create_ticket(ticket: TicketCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await crud_tickets.create_ticket(db=db, ticket=ticket, user_id=current_user.id)

@router.get("", response_model=List[TicketResponse])
async def list_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    status: Optional[TicketStatus] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await crud_tickets.get_tickets(db=db, user_id=current_user.id, skip=skip, limit=limit, status=status)

@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    ticket = await crud_tickets.get_ticket_by_ticket_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return ticket

@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(ticket_id: str, ticket_update: TicketUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    ticket = await crud_tickets.get_ticket_by_ticket_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    # Validate status transitions (example logic)
    if ticket.status == TicketStatus.Canceled:
        raise HTTPException(status_code=400, detail="Cannot update a canceled ticket")
        
    return await crud_tickets.update_ticket_status(db, ticket, ticket_update.status)

@router.delete("/{ticket_id}", status_code=204)
async def cancel_ticket(ticket_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    ticket = await crud_tickets.get_ticket_by_ticket_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    await crud_tickets.update_ticket_status(db, ticket, TicketStatus.Canceled)
    return
