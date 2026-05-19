from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "fpt-customer-chatbot-api"
    DATABASE_URL: str
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    AWS_REGION: str = "ap-southeast-1"
    S3_BUCKET_NAME: str = ""
    S3_UPLOAD_PREFIX: str = "uploads"
    AI_CORE_URL: str = "http://localhost:8001"

    class Config:
        env_file = ".env"

settings = Settings()
