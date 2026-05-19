from fastapi import Request
from fastapi.responses import JSONResponse

class NotFoundException(Exception):
    def __init__(self, detail: str):
        self.detail = detail

class UnauthorizedException(Exception):
    def __init__(self, detail: str = "Unauthorized"):
        self.detail = detail

class ForbiddenException(Exception):
    def __init__(self, detail: str = "Forbidden"):
        self.detail = detail

async def not_found_exception_handler(request: Request, exc: NotFoundException):
    return JSONResponse(
        status_code=404,
        content={"message": exc.detail},
    )

async def unauthorized_exception_handler(request: Request, exc: UnauthorizedException):
    return JSONResponse(
        status_code=401,
        content={"message": exc.detail},
        headers={"WWW-Authenticate": "Bearer"},
    )

async def forbidden_exception_handler(request: Request, exc: ForbiddenException):
    return JSONResponse(
        status_code=403,
        content={"message": exc.detail},
    )
