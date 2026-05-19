from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from models.ticket import TicketStatus

class TicketBase(BaseModel):
    content: str
    description: Optional[str] = None

class TicketCreate(TicketBase):
    pass

class TicketUpdate(BaseModel):
    status: TicketStatus

class TicketResponse(TicketBase):
    id: int
    ticket_id: str
    user_id: int
    status: TicketStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
