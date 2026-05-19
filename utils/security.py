from datetime import datetime, timedelta
from jose import jwt, JWTError
from typing import Optional
from config import settings
import bcrypt
import hashlib


def _password_digest(password: str) -> bytes:
    return hashlib.sha256(password.encode("utf-8")).hexdigest().encode("utf-8")

def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(_password_digest(plain_password), hashed_password.encode("utf-8"))

def get_password_hash(password):
    return bcrypt.hashpw(_password_digest(password), bcrypt.gensalt()).decode("utf-8")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
