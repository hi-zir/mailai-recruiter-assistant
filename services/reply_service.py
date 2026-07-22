from models import RecruiterJob


BASE_PROFILE = (
    "I am a senior Big Data and Data Engineering professional with approximately "
    "14 years of experience building distributed data platforms and backend "
    "systems. I am a U.S. citizen based in Charlotte, North Carolina, and I do "
    "not require sponsorship."
)

SKILL_ORDER = [
    "OpenShift",
    "OCP",
    "Kubernetes",
    "Docker",
    "Helm",
    "GitOps",
    "Argo CD",
    "Tekton",
    "Spark",
    "PySpark",
    "Scala",
    "Python",
    "Hadoop",
    "Kafka",
    "Hive",
    "AWS",
]


class ReplyService:
    def build_reply(self, job: RecruiterJob) -> str:
        greeting = (
            f"Hi {job.recruiter_name},"
            if job.recruiter_name
            else "Hello,"
        )

        role = job.job_title or "the opportunity"
        email_text = (
            f"{job.raw_subject} {job.raw_body} "
            + " ".join(job.required_skills)
        ).lower()

        matched_skills = [
            skill for skill in SKILL_ORDER if skill.lower() in email_text
        ][:7]

        skill_sentence = ""
        if matched_skills:
            skill_sentence = (
                "\n\nThe requirements align especially well with my experience "
                "in " + ", ".join(matched_skills) + "."
            )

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

        detail_request = ""
        if missing_details:
            detail_request = (
                "\n\nPlease also provide the "
                + ", ".join(missing_details)
                + "."
            )

        return (
            f"{greeting}\n\n"
            f"Thank you for reaching out regarding {role}.\n\n"
            f"{BASE_PROFILE}"
            f"{skill_sentence}\n\n"
            "The position appears relevant to my background. I have attached "
            "my updated résumé for your review."
            f"{detail_request}\n\n"
            "Best regards,\n"
            "Al Turker"
        )
