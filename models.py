from typing import Optional
from pydantic import BaseModel, Field


class RecruiterJob(BaseModel):
    message_id: str
    thread_id: Optional[str] = None
    recruiter_name: Optional[str] = None
    recruiter_email: str
    staffing_company: Optional[str] = None
    client_name: Optional[str] = None
    job_title: Optional[str] = None
    job_id: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None
    compensation: Optional[str] = None
    required_skills: list[str] = Field(default_factory=list)
    reply_requested: bool = False
    right_to_represent: bool = False
    sensitive_information_requested: bool = False
    confidence: float = 0.0
    raw_subject: str
    raw_body: str


class DuplicateResult(BaseModel):
    is_duplicate: bool
    matched_job_id: Optional[str] = None
    matched_recruiter_email: Optional[str] = None
    similarity: float = 0.0
    reason: Optional[str] = None


class DraftResult(BaseModel):
    created: bool
    draft_id: Optional[str] = None
    blocked_reason: Optional[str] = None
