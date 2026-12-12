"""App-served storage downloads for signed URLs (#1846, minimal path).

Verifies the signed token minted by `StorageAdapter.signed_url`, then
streams the object through the same adapter. Full upload/download
endpoints belong to the later sibling issue.
"""

from __future__ import annotations

import jwt
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from src.api.errors import ApiError
from src.storage.base import AccessDenied, NotFound, StorageUnavailable, verify_download_token
from src.storage.factory import build_storage

router = APIRouter(tags=["storage"])


def _download_name(raw: object, key: str) -> str:
    fallback = key.rsplit("/", 1)[-1] or "download"
    if not isinstance(raw, str):
        return fallback
    name = raw.replace('"', "_").replace("\\", "_").replace("\r", "_").replace("\n", "_")
    name = name.strip()
    return name or fallback


@router.get("/storage/download")
async def download(token: str):
    try:
        claims = verify_download_token(token)
    except jwt.InvalidTokenError:
        raise ApiError(403, "invalid or expired download URL", code="storage_url_invalid") from None
    key = claims.get("key")
    if not isinstance(key, str) or not key:
        raise ApiError(403, "invalid or expired download URL", code="storage_url_invalid")
    storage = build_storage()
    try:
        head = await storage.head(key)
    except NotFound:
        raise ApiError(404, "stored object not found", code="storage_not_found") from None
    except (AccessDenied, StorageUnavailable):
        raise ApiError(503, "storage unavailable", code="storage_unavailable") from None
    filename = _download_name(claims.get("name"), key)
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}

    async def stream():
        async with storage.open(key) as chunks:
            async for chunk in chunks:
                yield chunk

    return StreamingResponse(stream(), media_type=head.content_type, headers=headers)
