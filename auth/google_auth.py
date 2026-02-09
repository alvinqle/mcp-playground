from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

SCOPES: list[str] = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/drive.readonly",
]

_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
_TOKEN_PATH = os.getenv("GOOGLE_TOKEN_PATH", "token.json")


def get_credentials() -> Credentials:
    """Return valid Google OAuth2 credentials."""
    creds: Credentials | None = None
    token_path = Path(_TOKEN_PATH)

    # Try to load existing token
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    # If no valid creds, run the OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not Path(_CREDENTIALS_PATH).exists():
                raise FileNotFoundError(
                    f"Google OAuth credentials not found at '{_CREDENTIALS_PATH}'. "
                    "Download them from https://console.cloud.google.com/apis/credentials "
                    "and place the file in the project root (or set GOOGLE_CREDENTIALS_PATH)."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                _CREDENTIALS_PATH, SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save the token for next run
        token_path.write_text(creds.to_json())

    return creds


def gmail_service():
    """Return an authenticated Gmail API service instance."""
    return build("gmail", "v1", credentials=get_credentials())


def calendar_service():
    """Return an authenticated Google Calendar API service instance."""
    return build("calendar", "v3", credentials=get_credentials())


def drive_service():
    """Return an authenticated Google Drive API service instance."""
    return build("drive", "v3", credentials=get_credentials())
