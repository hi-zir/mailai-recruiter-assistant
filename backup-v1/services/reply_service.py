from models import RecruiterJob


PROFILE_SUMMARY = (
    "I am a senior Big Data and Data Engineering professional with approximately "
    "14 years of experience in Spark, Python, Scala, Hadoop, Kafka, Hive, AWS, "
    "distributed data pipelines, Docker, Kubernetes, and OpenShift. I am a U.S. "
    "citizen based in Charlotte, North Carolina, and I do not require sponsorship."
)


class ReplyService:
    def build_reply(self, job: RecruiterJob) -> str:
        greeting = f"Hi {job.recruiter_name}," if job.recruiter_name else "Hello,"

        role = job.job_title or "the opportunity"
        missing_details = []
        if not job.client_name:
            missing_details.append("client name")
        if not job.job_id:
            missing_details.append("job ID")
        if not job.compensation:
            missing_details.append("compensation range")
        if not job.employment_type:
            missing_details.append("employment type")
        if not job.location:
            missing_details.append("work location or remote arrangement")

        request = ""
        if missing_details:
            request = (
                "\n\nPlease also provide the "
                + ", ".join(missing_details)
                + "."
            )

        return (
            f"{greeting}\n\n"
            f"Thank you for reaching out regarding {role}.\n\n"
            f"{PROFILE_SUMMARY}\n\n"
            "The position appears relevant to my background. I have attached my "
            "updated résumé for your review."
            f"{request}\n\n"
            "Best regards,\n"
            "Al Turker"
        )
