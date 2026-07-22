import json
import re
from email.utils import parseaddr

from openai import OpenAI

from config import settings
from models import RecruiterJob


SYSTEM_PROMPT = '''
You extract recruiter job details from emails.
Return valid JSON only.
Do not invent missing values.
Set right_to_represent=true when the email asks for RTR, exclusive representation,
rate confirmation, or permission to submit.
Set sensitive_information_requested=true for SSN, date of birth, passport,
driver license, banking, identity documents, or similar sensitive data.
'''


class RecruiterService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key)

    def extract(self, parsed_email: dict[str, str]) -> RecruiterJob | None:
        sender_name, sender_email = parseaddr(
            parsed_email["reply_to"] or parsed_email["from"]
        )
        if not sender_email:
            return None

        schema_prompt = {
            "subject": parsed_email["subject"],
            "sender_name": sender_name,
            "sender_email": sender_email,
            "body": parsed_email["body"][:18000],
            "required_output": {
                "is_recruiter_email": "boolean",
                "recruiter_name": "string or null",
                "staffing_company": "string or null",
                "client_name": "string or null",
                "job_title": "string or null",
                "job_id": "string or null",
                "location": "string or null",
                "employment_type": "string or null",
                "compensation": "string or null",
                "required_skills": ["strings"],
                "reply_requested": "boolean",
                "right_to_represent": "boolean",
                "sensitive_information_requested": "boolean",
                "confidence": "number 0 to 1",
            },
        }

        response = self.client.chat.completions.create(
            model=settings.openai_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(schema_prompt)},
            ],
        )
        data = json.loads(response.choices[0].message.content)

        if not data.get("is_recruiter_email") or data.get("confidence", 0) < 0.65:
            return None

        return RecruiterJob(
            message_id=parsed_email["message_id"],
            thread_id=parsed_email["thread_id"] or None,
            recruiter_name=data.get("recruiter_name") or sender_name or None,
            recruiter_email=sender_email,
            staffing_company=data.get("staffing_company"),
            client_name=data.get("client_name"),
            job_title=data.get("job_title"),
            job_id=data.get("job_id"),
            location=data.get("location"),
            employment_type=data.get("employment_type"),
            compensation=data.get("compensation"),
            required_skills=data.get("required_skills") or [],
            reply_requested=bool(data.get("reply_requested")),
            right_to_represent=bool(data.get("right_to_represent")),
            sensitive_information_requested=bool(
                data.get("sensitive_information_requested")
            ),
            confidence=float(data.get("confidence", 0)),
            raw_subject=parsed_email["subject"],
            raw_body=parsed_email["body"],
        )
