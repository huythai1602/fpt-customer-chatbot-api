from pydantic import BaseModel
from typing import Optional

class ChatMessageCreate(BaseModel):
    content: str

class ChatMessageResponse(BaseModel):
    role: str
    content: str
    status: Optional[str] = None

class ChatConfirm(BaseModel):
    action: str # 'confirm' or 'cancel'
