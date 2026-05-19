from unittest.mock import patch

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_s3_file_upload_endpoint(client: AsyncClient):
    mocked_upload = {
        "message": "File uploaded successfully",
        "bucket": "fastapi-app-files-test",
        "key": "uploads/123_example.txt",
        "filename": "example.txt",
        "content_type": "text/plain",
    }

    with patch("routers.files.upload_file_to_s3", return_value=mocked_upload):
        response = await client.post(
            "/files/upload",
            files={"file": ("example.txt", b"hello aws", "text/plain")},
        )

    assert response.status_code == 201
    assert response.json() == mocked_upload
