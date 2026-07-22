import base64
import mimetypes
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from email.utils import parseaddr
from config import settings


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]

class GmailService:
    def __init__(self) -> None:
        self.service = build("gmail", "v1", credentials=self._credentials())
        self.user_email = (
            self.service.users()
            .getProfile(userId="me")
            .execute()["emailAddress"]
            .lower()
        )

    def _credentials(self) -> Credentials:
        creds = None
        if settings.gmail_token_path.exists():
            creds = Credentials.from_authorized_user_file(
                str(settings.gmail_token_path), SCOPES
            )

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(settings.gmail_credentials_path), SCOPES
            )
            creds = flow.run_local_server(port=0)

        settings.gmail_token_path.write_text(creds.to_json())
        return creds

    def search_candidate_messages(
        self,
        max_results: int = 25,
    ) -> list[dict[str, Any]]:
        query = (
            'newer_than:7d '
            '-from:me '
            '-in:sent '
            '-in:drafts '
            '(recruiter OR staffing OR "job opportunity" '
            'OR "right to represent" OR RTR OR "updated resume" '
            'OR "job description")'
        )

        result = self.service.users().messages().list(
            userId="me",
            q=query,
            maxResults=max_results,
        ).execute()

        messages = result.get("messages", [])
        return [self.get_message(item["id"]) for item in messages]
    def is_from_current_user(self, parsed_email: dict[str, str]) -> bool:
        """Return True when the message was sent from this Gmail account."""
        _, sender_email = parseaddr(parsed_email.get("from", ""))
        return sender_email.lower() == self.user_email


    def thread_has_draft(self, thread_id: str | None) -> bool:
        """Return True when Gmail already contains a draft in this thread."""
        if not thread_id:
            return False

        thread = self.service.users().threads().get(
            userId="me",
            id=thread_id,
            format="metadata",
        ).execute()

        return any(
            "DRAFT" in message.get("labelIds", [])
            for message in thread.get("messages", [])
        )
    def get_message(self, message_id: str) -> dict[str, Any]:
        return self.service.users().messages().get(
            userId="me", id=message_id, format="full"
        ).execute()

    @staticmethod
    def _header(message: dict[str, Any], name: str) -> str:
        headers = message.get("payload", {}).get("headers", [])
        for header in headers:
            if header.get("name", "").lower() == name.lower():
                return header.get("value", "")
        return ""

    @classmethod
    def parse_message(cls, message: dict[str, Any]) -> dict[str, str]:
        payload = message.get("payload", {})
        body = cls._extract_text(payload)
        return {
            "message_id": message["id"],
            "thread_id": message.get("threadId", ""),
            "subject": cls._header(message, "Subject"),
            "from": cls._header(message, "From"),
            "reply_to": cls._header(message, "Reply-To"),
            "message_id_header": cls._header(message, "Message-ID"),
            "body": body,
        }

    @classmethod
    def _extract_text(cls, payload: dict[str, Any]) -> str:
        mime_type = payload.get("mimeType", "")
        body_data = payload.get("body", {}).get("data")

        if body_data and mime_type in {"text/plain", "text/html"}:
            decoded = base64.urlsafe_b64decode(body_data).decode(
                "utf-8", errors="replace"
            )
            return decoded

        texts: list[str] = []
        for part in payload.get("parts", []):
            text = cls._extract_text(part)
            if text:
                texts.append(text)
        return "\n".join(texts)

    def create_reply_draft(
        self,
        *,
        to_email: str,
        subject: str,
        body: str,
        thread_id: str | None,
        original_message_id: str | None,
        attachment_path: Path,
    ) -> str:
        message = EmailMessage()
        message["To"] = to_email
        message["Subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
        if original_message_id:
            message["In-Reply-To"] = original_message_id
            message["References"] = original_message_id
        message.set_content(body)

        mime_type, _ = mimetypes.guess_type(attachment_path.name)
        maintype, subtype = (mime_type or "application/octet-stream").split("/", 1)
        message.add_attachment(
            attachment_path.read_bytes(),
            maintype=maintype,
            subtype=subtype,
            filename=attachment_path.name,
        )

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        payload: dict[str, Any] = {"message": {"raw": raw}}
        if thread_id:
            payload["message"]["threadId"] = thread_id

        draft = self.service.users().drafts().create(
            userId="me", body=payload
        ).execute()
        return draft["id"]
