from __future__ import annotations

import base64
from email.mime.text import MIMEText

from auth.google_auth import gmail_service


def _header(headers: list[dict], name: str) -> str:
    """Extract a header value by name from a Gmail message header list."""
    for h in headers:
        if h["name"].lower() == name.lower():
            return h["value"]
    return ""


def _parse_message_summary(msg: dict) -> dict:
    """Turn a raw Gmail message into a concise summary dict."""
    headers = msg.get("payload", {}).get("headers", [])
    return {
        "id": msg["id"],
        "threadId": msg.get("threadId"),
        "subject": _header(headers, "Subject"),
        "from": _header(headers, "From"),
        "to": _header(headers, "To"),
        "date": _header(headers, "Date"),
        "snippet": msg.get("snippet", ""),
    }


def _extract_body(payload: dict) -> str:
    """Recursively extract the plain-text body from a message payload."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

    for part in payload.get("parts", []):
        text = _extract_body(part)
        if text:
            return text
    return ""


def list_emails(max_results: int = 10, label: str = "INBOX") -> list[dict]:
    """List recent emails from a Gmail label.

    Args:
        max_results: Maximum number of emails to return (default 10, max 50).
        label: Gmail label to read from (default "INBOX").

    Returns:
        A list of email summary dicts with id, subject, from, date, and snippet.
    """
    max_results = min(max_results, 50)
    service = gmail_service()
    result = (
        service.users()
        .messages()
        .list(userId="me", labelIds=[label], maxResults=max_results)
        .execute()
    )
    messages = result.get("messages", [])
    if not messages:
        return []

    summaries = []
    for msg_ref in messages:
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg_ref["id"], format="metadata",
                 metadataHeaders=["Subject", "From", "To", "Date"])
            .execute()
        )
        summaries.append(_parse_message_summary(msg))
    return summaries


def read_email(message_id: str) -> dict:
    """Read the full content of a specific email.

    Args:
        message_id: The Gmail message ID (from list_emails or search_emails).

    Returns:
        A dict with email metadata and the plain-text body.
    """
    service = gmail_service()
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=message_id, format="full")
        .execute()
    )
    summary = _parse_message_summary(msg)
    summary["body"] = _extract_body(msg.get("payload", {}))
    summary["labelIds"] = msg.get("labelIds", [])
    return summary


def send_email(to: str, subject: str, body: str) -> dict:
    """Send an email from your Gmail account.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Plain-text email body.

    Returns:
        A dict with the sent message id and threadId.
    """
    service = gmail_service()
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    sent = (
        service.users()
        .messages()
        .send(userId="me", body={"raw": raw})
        .execute()
    )
    return {"id": sent["id"], "threadId": sent.get("threadId")}


def search_emails(query: str, max_results: int = 10) -> list[dict]:
    """Search emails using Gmail query syntax.

    Args:
        query: Gmail search query (e.g. "from:alice subject:meeting").
        max_results: Maximum number of results (default 10, max 50).

    Returns:
        A list of email summary dicts matching the query.
    """
    max_results = min(max_results, 50)
    service = gmail_service()
    result = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=max_results)
        .execute()
    )
    messages = result.get("messages", [])
    if not messages:
        return []

    summaries = []
    for msg_ref in messages:
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg_ref["id"], format="metadata",
                 metadataHeaders=["Subject", "From", "To", "Date"])
            .execute()
        )
        summaries.append(_parse_message_summary(msg))
    return summaries
