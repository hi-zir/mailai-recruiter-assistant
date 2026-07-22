from models import RecruiterJob


PROFESSIONAL_SUMMARY = (
    "I am an experienced Data and Big Data Engineer with 15 years of IT "
    "experience, including approximately 8 years working with Big Data "
    "platforms. My background includes architecture, development, DevOps, "
    "administration, and CI/CD across Hadoop/HaaS, AWS, Spark, Kafka, Hive, "
    "OpenShift, Kubernetes, and Docker. I have hands-on development experience "
    "with Scala, Python, Java, Linux shell scripting, SPARQL, Excel VBA, SSIS, "
    "SSRS, DataStage, Informatica, Netezza, SQL Server, Teradata, RHEL, and SUSE."
)

CONTACT_DETAILS = """Full Name: Alper T. Turker
Phone: (704) 817-0804
Email: sql.alp@gmail.com
Skype: alpertankut@hotmail.com or sql.alp@gmail.com
LinkedIn: https://www.linkedin.com/in/alper-t-turker-69260291/
Stack Overflow: https://stackoverflow.com/users/3269809/alper-t-turker
GitHub: https://github.com/hi-zir
Education: SUNY — State University of New York, IT
Current Location: Charlotte, NC
Interview Availability: Afternoons with two days' notice
Work Authorization: U.S. Citizen
Relocation: Yes"""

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
    "Databricks",
    "SQL",
    "SSIS",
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
            skill
            for skill in SKILL_ORDER
            if skill.lower() in email_text
        ][:8]

        skill_sentence = ""
        if matched_skills:
            skill_sentence = (
                "\n\nThis opportunity aligns particularly well with my "
                "experience in "
                + ", ".join(matched_skills)
                + "."
            )

        missing_details = []

        if not job.client_name:
            missing_details.append("client name")

        if not job.job_id:
            missing_details.append("job ID or requisition number")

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
            f"Thank you for reaching out regarding the {role} position.\n\n"
            "Professional Summary:\n"
            f"{PROFESSIONAL_SUMMARY}"
            f"{skill_sentence}\n\n"
            "I am interested in Big Data, Data Engineering, OpenShift, "
            "cloud data platform, and AI-adjacent engineering opportunities. "
            "My updated résumé is attached for your review."
            f"{detail_request}\n\n"
            "Contact and Availability:\n"
            f"{CONTACT_DETAILS}\n\n"
            "Best regards,\n"
            "Alper T. Turker"
        )
