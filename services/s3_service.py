import uuid
from pathlib import Path
import re

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import UploadFile

from config import settings


class S3UploadError(Exception):
    pass


def _safe_object_key(filename: str) -> str:
    original_name = Path(filename or "upload.bin").name
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", original_name) or "upload.bin"
    prefix = settings.S3_UPLOAD_PREFIX.strip("/")
    object_name = f"{uuid.uuid4()}_{safe_name}"
    return f"{prefix}/{object_name}" if prefix else object_name


def upload_file_to_s3(file: UploadFile) -> dict:
    if not settings.S3_BUCKET_NAME:
        raise S3UploadError("S3_BUCKET_NAME is not configured")

    key = _safe_object_key(file.filename)
    extra_args = {}
    if file.content_type:
        extra_args["ContentType"] = file.content_type

    client = boto3.client("s3", region_name=settings.AWS_REGION)

    try:
        file.file.seek(0)
        client.upload_fileobj(
            file.file,
            settings.S3_BUCKET_NAME,
            key,
            ExtraArgs=extra_args or None,
        )
    except ClientError as exc:
        message = exc.response.get("Error", {}).get("Message", str(exc))
        raise S3UploadError(f"S3 upload failed: {message}") from exc
    except BotoCoreError as exc:
        raise S3UploadError(str(exc)) from exc

    return {
        "message": "File uploaded successfully",
        "bucket": settings.S3_BUCKET_NAME,
        "key": key,
        "filename": file.filename,
        "content_type": file.content_type,
    }
