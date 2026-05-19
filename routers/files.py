from fastapi import APIRouter, File, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from services.s3_service import S3UploadError, upload_file_to_s3

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
):
    try:
        return await run_in_threadpool(upload_file_to_s3, file)
    except S3UploadError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
