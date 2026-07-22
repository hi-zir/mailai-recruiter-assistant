from models import RecruiterJob
from services.duplicate_service import DuplicateService


def build_job(**overrides):
    data = {
        "message_id": "message-1",
        "recruiter_email": "recruiter@example.com",
        "raw_subject": "Data Engineer",
        "raw_body": "Spark Scala Hadoop data engineering position",
    }
    data.update(overrides)
    return RecruiterJob(**data)


def test_job_model_builds():
    job = build_job(job_id="ABC123")
    assert job.job_id == "ABC123"


def test_unrelated_data_engineer_roles_are_not_duplicates(monkeypatch):
    existing = [
        {
            "job_id": None,
            "client_name": None,
            "job_title": "AWS Data Engineer",
            "location": "Atlanta, GA",
            "body": (
                "Python Spark Hadoop AWS Glue Redshift S3 big data role. "
                "Best regards recruiter signature confidentiality notice"
            ),
            "recruiter_email": "aws-recruiter@example.com",
        }
    ]

    monkeypatch.setattr(
        "services.duplicate_service.list_existing_jobs",
        lambda: existing,
    )

    candidate = build_job(
        job_title="Sr. Data Engineer (SQL Server / SSIS / AWS)",
        location="Remote",
        raw_body=(
            "SQL Server SSIS CDC ingestion pipelines query tuning "
            "indexing and data replication"
        ),
    )

    result = DuplicateService().check(candidate)

    assert not result.is_duplicate


def test_exact_job_id_is_duplicate(monkeypatch):
    existing = [
        {
            "job_id": "JOB-123",
            "client_name": "Bank Client",
            "job_title": "Data Engineer",
            "location": "Charlotte, NC",
            "body": "Spark Python Hadoop",
            "recruiter_email": "vendor@example.com",
        }
    ]

    monkeypatch.setattr(
        "services.duplicate_service.list_existing_jobs",
        lambda: existing,
    )

    candidate = build_job(
        job_id="job-123",
        job_title="Senior Data Engineer",
    )

    result = DuplicateService().check(candidate)

    assert result.is_duplicate
    assert result.reason == "Exact job ID match"
