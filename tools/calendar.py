from __future__ import annotations

from datetime import datetime, timedelta, timezone

from auth.google_auth import calendar_service


# ---------------------------------------------------------------------------
# MCP Tools (registered in server.py)
# ---------------------------------------------------------------------------


def list_calendars() -> list[dict]:
    """List all calendars accessible by the authenticated account.

    Returns:
        A list of dicts with calendar id, summary (name), and description.
    """
    service = calendar_service()
    result = service.calendarList().list().execute()
    calendars = result.get("items", [])
    return [
        {
            "id": cal["id"],
            "summary": cal.get("summary", ""),
            "description": cal.get("description", ""),
            "primary": cal.get("primary", False),
        }
        for cal in calendars
    ]


def list_events(days_ahead: int = 7, calendar_id: str = "primary", max_results: int = 20) -> list[dict]:
    """List upcoming events from a calendar.

    Args:
        days_ahead: How many days ahead to look (default 7).
        calendar_id: Calendar to query (default "primary").
        max_results: Maximum events to return (default 20, max 50).

    Returns:
        A list of event dicts with id, summary, start, end, location, and description.
    """
    max_results = min(max_results, 50)
    service = calendar_service()

    now = datetime.now(timezone.utc)
    time_min = now.isoformat()
    time_max = (now + timedelta(days=days_ahead)).isoformat()

    result = (
        service.events()
        .list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )
    events = result.get("items", [])
    return [
        {
            "id": evt["id"],
            "summary": evt.get("summary", "(no title)"),
            "start": evt.get("start", {}).get("dateTime", evt.get("start", {}).get("date", "")),
            "end": evt.get("end", {}).get("dateTime", evt.get("end", {}).get("date", "")),
            "location": evt.get("location", ""),
            "description": evt.get("description", ""),
            "htmlLink": evt.get("htmlLink", ""),
        }
        for evt in events
    ]


def create_event(
    summary: str,
    start: str,
    end: str,
    description: str = "",
    calendar_id: str = "primary",
    timezone_name: str = "America/Los_Angeles",
) -> dict:
    """Create a new event on a Google Calendar.

    Args:
        summary: Event title.
        start: Start datetime in ISO 8601 format (e.g. "2026-02-10T09:00:00").
        end: End datetime in ISO 8601 format (e.g. "2026-02-10T10:00:00").
        description: Optional event description.
        calendar_id: Calendar to create the event in (default "primary").
        timezone_name: IANA timezone name (default "America/Los_Angeles").

    Returns:
        A dict with the created event id, summary, start, end, and htmlLink.
    """
    service = calendar_service()
    event_body = {
        "summary": summary,
        "description": description,
        "start": {"dateTime": start, "timeZone": timezone_name},
        "end": {"dateTime": end, "timeZone": timezone_name},
    }
    created = (
        service.events()
        .insert(calendarId=calendar_id, body=event_body)
        .execute()
    )
    return {
        "id": created["id"],
        "summary": created.get("summary", ""),
        "start": created.get("start", {}).get("dateTime", ""),
        "end": created.get("end", {}).get("dateTime", ""),
        "htmlLink": created.get("htmlLink", ""),
    }
