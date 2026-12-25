import re
import uuid
from urllib.parse import quote

import httpx
from fastapi import HTTPException

from app.core.config import settings


def _configured() -> bool:
    return bool(
        settings.dropbox_app_key
        and settings.dropbox_app_secret
        and settings.dropbox_refresh_token
    )


def _root() -> str:
    root = (settings.dropbox_root_folder or "/sikshasathi-project/student-pdfs").strip()
    root = "/" + root.strip("/")
    if ".." in root.split("/"):
        raise HTTPException(status_code=503, detail="Dropbox storage folder configuration is invalid.")
    return root


async def _access_token(client: httpx.AsyncClient) -> str:
    if not _configured():
        raise HTTPException(
            status_code=503,
            detail="Dropbox PDF storage is not configured. Add the Dropbox app key, app secret and refresh token to the backend environment.",
        )
    try:
        response = await client.post(
            "https://api.dropbox.com/oauth2/token",
            data={
                "grant_type": "refresh_token",
                "refresh_token": settings.dropbox_refresh_token,
            },
            auth=(settings.dropbox_app_key, settings.dropbox_app_secret),
        )
        response.raise_for_status()
        token = response.json().get("access_token")
        if not token:
            raise ValueError("Dropbox did not return an access token")
        return token
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="Dropbox authentication failed. Check the Dropbox app credentials and refresh token.") from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not authenticate with Dropbox. Please try again.") from exc


async def upload_student_pdf(user_id: str, filename: str, data: bytes) -> dict:
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._") or "study-material.pdf"
    root = _root()
    student_folder = f"{root}/{quote(str(user_id), safe='')}"
    storage_path = f"{student_folder}/{uuid.uuid4().hex}_{safe_name}"
    async with httpx.AsyncClient(timeout=40) as client:
        token = await _access_token(client)
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        try:
            # Create the private app folder and the current student's isolated folder.
            root_response = await client.post(
                "https://api.dropboxapi.com/2/files/create_folder_v2",
                headers=headers,
                json={"path": root, "autorename": False},
            )
            if root_response.status_code not in (200, 409):
                root_response.raise_for_status()
            folder_response = await client.post(
                "https://api.dropboxapi.com/2/files/create_folder_v2",
                headers=headers,
                json={"path": student_folder, "autorename": False},
            )
            if folder_response.status_code not in (200, 409):
                folder_response.raise_for_status()
            upload_response = await client.post(
                "https://content.dropboxapi.com/2/files/upload",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/octet-stream",
                    "Dropbox-API-Arg": __import__("json").dumps({
                        "path": storage_path,
                        "mode": "add",
                        "autorename": False,
                        "mute": True,
                    }),
                },
                content=data,
            )
            upload_response.raise_for_status()
            metadata = upload_response.json()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail="Dropbox could not save this PDF. Check the app's folder permissions and available storage.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail="Could not reach Dropbox storage. Please try again.") from exc
    return {
        "stored": True,
        "filename": filename,
        "storage_path": metadata.get("path_lower", storage_path),
        "size_bytes": len(data),
        "provider": "dropbox",
    }


def _validate_owner_path(user_id: str, path: str) -> str:
    normalized = (path or "").strip()
    prefix = f"{_root()}/{quote(str(user_id), safe='')}/"
    if not normalized.startswith(prefix) or ".." in normalized.split("/") or "\\" in normalized:
        raise HTTPException(status_code=403, detail="You can only access PDFs saved in your own library.")
    return normalized


async def create_pdf_download_link(user_id: str, path: str) -> dict:
    owned_path = _validate_owner_path(user_id, path)
    async with httpx.AsyncClient(timeout=20) as client:
        token = await _access_token(client)
        try:
            response = await client.post(
                "https://api.dropboxapi.com/2/files/get_temporary_link",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json={"path": owned_path},
            )
            response.raise_for_status()
            link = response.json().get("link")
            if not link:
                raise ValueError("Dropbox did not return a download link")
            return {"signed_url": link, "expires_in": 14400}
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 409:
                raise HTTPException(status_code=404, detail="The original PDF could not be found in your private library.") from exc
            raise HTTPException(status_code=502, detail="Dropbox could not create a secure PDF download link.") from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise HTTPException(status_code=502, detail="Could not create a secure PDF download link.") from exc


async def delete_student_pdf(user_id: str, path: str) -> None:
    owned_path = _validate_owner_path(user_id, path)
    async with httpx.AsyncClient(timeout=20) as client:
        token = await _access_token(client)
        try:
            response = await client.post(
                "https://api.dropboxapi.com/2/files/delete_v2",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json={"path": owned_path},
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 409:
                raise HTTPException(status_code=404, detail="The original PDF could not be found in your private library.") from exc
            raise HTTPException(status_code=502, detail="Dropbox could not delete this PDF.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail="Could not reach Dropbox storage. Please try again.") from exc
