from __future__ import annotations

from auth.google_auth import drive_service


def list_files(max_results: int = 20, folder_id: str | None = None) -> list[dict]:
    """List files in Google Drive.

    Args:
        max_results: Maximum number of files to return (default 20, max 100).
        folder_id: Optional folder ID to list contents of. If omitted, lists
                   recent files across the entire Drive.

    Returns:
        A list of file dicts with id, name, mimeType, modifiedTime, and size.
    """
    max_results = min(max_results, 100)
    service = drive_service()

    query = f"'{folder_id}' in parents" if folder_id else None
    fields = "files(id, name, mimeType, modifiedTime, size, webViewLink)"

    result = (
        service.files()
        .list(
            q=query,
            pageSize=max_results,
            fields=fields,
            orderBy="modifiedTime desc",
        )
        .execute()
    )
    return [
        {
            "id": f["id"],
            "name": f["name"],
            "mimeType": f.get("mimeType", ""),
            "modifiedTime": f.get("modifiedTime", ""),
            "size": f.get("size", ""),
            "webViewLink": f.get("webViewLink", ""),
        }
        for f in result.get("files", [])
    ]


def read_file(file_id: str) -> dict:
    """Read the content of a text-based file from Google Drive.

    Works with Google Docs (exported as plain text), plain text files,
    and other text-based formats. Binary files will return metadata only.

    Args:
        file_id: The Drive file ID.

    Returns:
        A dict with file metadata and content (if text-based).
    """
    service = drive_service()

    # Get file metadata
    meta = (
        service.files()
        .get(fileId=file_id, fields="id, name, mimeType, modifiedTime, size, webViewLink")
        .execute()
    )

    mime = meta.get("mimeType", "")
    content = ""

    # Google Workspace docs -> export as plain text
    google_export_map = {
        "application/vnd.google-apps.document": "text/plain",
        "application/vnd.google-apps.spreadsheet": "text/csv",
        "application/vnd.google-apps.presentation": "text/plain",
    }

    if mime in google_export_map:
        content = (
            service.files()
            .export(fileId=file_id, mimeType=google_export_map[mime])
            .execute()
            .decode("utf-8", errors="replace")
        )
    elif mime.startswith("text/") or mime in (
        "application/json",
        "application/xml",
        "application/javascript",
    ):
        content = (
            service.files()
            .get_media(fileId=file_id)
            .execute()
            .decode("utf-8", errors="replace")
        )
    else:
        content = f"[Binary file — cannot display content for mimeType: {mime}]"

    return {
        "id": meta["id"],
        "name": meta["name"],
        "mimeType": mime,
        "modifiedTime": meta.get("modifiedTime", ""),
        "webViewLink": meta.get("webViewLink", ""),
        "content": content,
    }


def search_files(query: str, max_results: int = 20) -> list[dict]:
    """Search for files in Google Drive.

    Args:
        query: Search query string. Supports Drive search syntax
               (e.g. "name contains 'report'" or "mimeType = 'application/pdf'").
               A plain string will search by file name.
        max_results: Maximum number of results (default 20, max 100).

    Returns:
        A list of matching file dicts with id, name, mimeType, and modifiedTime.
    """
    max_results = min(max_results, 100)
    service = drive_service()

    # If the query doesn't look like Drive query syntax, wrap it as a name search
    if "=" not in query and "contains" not in query and "in" not in query:
        query = f"name contains '{query}'"

    fields = "files(id, name, mimeType, modifiedTime, size, webViewLink)"

    result = (
        service.files()
        .list(
            q=query,
            pageSize=max_results,
            fields=fields,
            orderBy="modifiedTime desc",
        )
        .execute()
    )
    return [
        {
            "id": f["id"],
            "name": f["name"],
            "mimeType": f.get("mimeType", ""),
            "modifiedTime": f.get("modifiedTime", ""),
            "size": f.get("size", ""),
            "webViewLink": f.get("webViewLink", ""),
        }
        for f in result.get("files", [])
    ]
