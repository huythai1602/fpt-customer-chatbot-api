from fastapi import APIRouter, Depends
from schemas.user import UserResponse
from models.user import User
from dependencies import get_current_user

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
