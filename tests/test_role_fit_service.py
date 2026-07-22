from models import RecruiterJob
from services.role_fit_service import RoleFitService


def build_job(title: str, body: str = "") -> RecruiterJob:
    return RecruiterJob(
        message_id="test-message",
        recruiter_email="recruiter@example.com",
        job_title=title,
        raw_subject=title,
        raw_body=body,
    )


def test_openshift_engineer_is_target():
    result = RoleFitService().evaluate(
        build_job(
            "OpenShift Engineer",
            "Hands-on OCP Kubernetes Helm GitOps platform engineering",
        )
    )
    assert result.is_target
    assert result.score >= 60


def test_solution_architect_is_excluded():
    result = RoleFitService().evaluate(
        build_job(
            "OpenShift Solution Architect",
            "OpenShift Kubernetes presales architecture",
        )
    )
    assert not result.is_target


def test_java_only_role_is_not_target():
    result = RoleFitService().evaluate(
        build_job(
            "Senior Java Developer",
            "Core Java Spring Boot development",
        )
    )
    assert not result.is_target


def test_pyspark_data_engineer_is_target():
    result = RoleFitService().evaluate(
        build_job(
            "Lead Data Engineer",
            "PySpark Spark Hadoop Kafka data pipelines",
        )
    )
    assert result.is_target


def test_sql_server_data_engineer_is_target():
    result = RoleFitService().evaluate(
        build_job(
            "Sr. Data Engineer (SQL Server / SSIS / AWS)",
            "Data ingestion pipelines, ETL, SQL Server, SSIS and AWS",
        )
    )
    assert result.is_target
    assert result.score >= 60


def test_certification_name_does_not_trigger_devops_exclusion():
    result = RoleFitService().evaluate(
        build_job(
            "Senior AWS Cloud Developer",
            "AWS DevOps Engineer Professional certification preferred",
        )
    )
    assert "devops engineer" not in result.excluded_signals
