from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.conversation import Conversation
from services.ai_adapter import ai_adapter
import uuid


async def start_conversation(db: AsyncSession, user_id: int):
    conv_id = str(uuid.uuid4())
    db_conv = Conversation(conversation_id=conv_id, user_id=user_id)
    db.add(db_conv)
    await db.commit()
    await db.refresh(db_conv)
    await ai_adapter.init_conversation(conv_id, {"user_id": user_id})
    return db_conv


async def send_message(db: AsyncSession, conversation_id: str, message: str, user_id: int, jwt_token: str = None):
    result = await db.execute(
        select(Conversation).filter(
            Conversation.conversation_id == conversation_id,
            Conversation.user_id == user_id,
        )
    )
    conv = result.scalars().first()
    if not conv:
        raise ValueError("Conversation not found")

    return await ai_adapter.send_message(conversation_id, message, jwt_token=jwt_token)


async def confirm_action(db: AsyncSession, conversation_id: str, action: str, user_id: int, jwt_token: str = None):
    """Forward confirmation to AI Core. The AI tool itself calls the Backend
    HTTP API to create the ticket/booking, so no manual CRUD here."""
    return await ai_adapter.confirm_action(conversation_id, action, jwt_token=jwt_token)


async def get_history(conversation_id: str):
    return await ai_adapter.get_history(conversation_id)
