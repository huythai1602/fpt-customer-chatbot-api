from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.ticket import Ticket, TicketStatus
from schemas.ticket import TicketCreate
import uuid

async def create_ticket(db: AsyncSession, ticket: TicketCreate, user_id: int):
    db_ticket = Ticket(
        ticket_id=str(uuid.uuid4()),
        content=ticket.content,
        description=ticket.description,
        user_id=user_id,
        status=TicketStatus.Pending
    )
    db.add(db_ticket)
    await db.commit()
    await db.refresh(db_ticket)
    return db_ticket

async def get_tickets(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 10, status: TicketStatus = None):
    query = select(Ticket).filter(Ticket.user_id == user_id)
    if status:
        query = query.filter(Ticket.status == status)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_ticket_by_ticket_id(db: AsyncSession, ticket_id: str):
    result = await db.execute(select(Ticket).filter(Ticket.ticket_id == ticket_id))
    return result.scalars().first()

async def update_ticket_status(db: AsyncSession, db_ticket: Ticket, status: TicketStatus):
    db_ticket.status = status
    db.add(db_ticket)
    await db.commit()
    await db.refresh(db_ticket)
    return db_ticket
