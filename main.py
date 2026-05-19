from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from db import engine, Base
from contextlib import asynccontextmanager

from utils.exceptions import (
    NotFoundException, not_found_exception_handler,
    UnauthorizedException, unauthorized_exception_handler,
    ForbiddenException, forbidden_exception_handler)
from routers import auth, users, tickets, bookings, chat, files
import logging

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()

app = FastAPI(title="FPT Customer Chatbot API", lifespan=lifespan)

# Exception Handlers
app.add_exception_handler(NotFoundException, not_found_exception_handler)
app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)
app.add_exception_handler(ForbiddenException, forbidden_exception_handler)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"message": "Validation Error", "details": exc.errors()},
    )

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logging.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error"},
    )

@app.get("/")
async def root():
    return {"message": "Welcome to FPT Customer Chatbot API"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# Include Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tickets.router)
app.include_router(bookings.router)
app.include_router(chat.router)
app.include_router(files.router)
