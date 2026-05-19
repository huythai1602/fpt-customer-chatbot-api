from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from db import get_db
from models.user import User
from schemas.chat import ChatMessageCreate, ChatMessageResponse, ChatConfirm
from pydantic import BaseModel
from services import chat_service
from dependencies import get_current_user

router = APIRouter(prefix="/api/v1/chat/conversations", tags=["chat"])

class ConversationResponse(BaseModel):
    id: int
    conversation_id: str
    user_id: int
    class Config:
        from_attributes = True


def _extract_token(request: Request) -> str:
    """Extract the raw JWT token from the Authorization header."""
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:]
    return ""


@router.post("", response_model=ConversationResponse, status_code=201)
async def start_conversation(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await chat_service.start_conversation(db, current_user.id)

@router.post("/{conversation_id}/messages", response_model=ChatMessageResponse)
async def send_message(
    conversation_id: str,
    message: ChatMessageCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        token = _extract_token(request)
        return await chat_service.send_message(db, conversation_id, message.content, current_user.id, jwt_token=token)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{conversation_id}/confirm", response_model=ChatMessageResponse)
async def confirm_action(
    conversation_id: str,
    confirm: ChatConfirm,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        token = _extract_token(request)
        return await chat_service.confirm_action(db, conversation_id, confirm.action, current_user.id, jwt_token=token)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{conversation_id}", response_model=List[dict])
async def get_history(conversation_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await chat_service.get_history(conversation_id)
