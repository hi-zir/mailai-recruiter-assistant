import re

from rapidfuzz import fuzz

from database import list_existing_jobs
from models import DuplicateResult, RecruiterJob


class DuplicateService:
    """
    Detect duplicate submissions using reliable structured fields.

    Priority:
    1. Exact job ID
    2. Same client plus similar title
    3. Very similar title, location, and core description

    Recruiter signatures and long boilerplate are excluded from scoring.
    """

    SIMILAR_TITLE_THRESHOLD = 0.88
    STRICT_COMBINED_THRESHOLD = 0.90

    @staticmethod
    def normalize(value: str | None) -> str:
        if not value:
            return ""

        value = value.lower()
        value = re.sub(r"<[^>]+>", " ", value)
        value = re.sub(r"[^a-z0-9+#./ ]+", " ", value)
        value = re.sub(r"\s+", " ", value)
        return value.strip()

    @classmethod
    def clean_description(cls, body: str | None) -> str:
        """
        Keep only the first useful portion of the job description and remove
        common recruiter/footer text.
        """
        text = cls.normalize(body)

        footer_markers = [
            "best regards",
            "kind regards",
            "thanks and regards",
            "sincerely",
            "unsubscribe",
            "confidentiality notice",
            "this email and any attachments",
            "linkedin",
            "phone",
            "fax",
        ]

        cut_positions = [
            text.find(marker)
            for marker in footer_markers
            if text.find(marker) != -1
        ]

        if cut_positions:
            text = text[: min(cut_positions)]

        # Limit boilerplate influence.
        return " ".join(text.split()[:500])

    @staticmethod
    def ratio(left: str, right: str) -> float:
        if not left or not right:
            return 0.0
        return fuzz.token_set_ratio(left, right) / 100

    def check(self, candidate: RecruiterJob) -> DuplicateResult:
        candidate_job_id = self.normalize(candidate.job_id)
        candidate_client = self.normalize(candidate.client_name)
        candidate_title = self.normalize(candidate.job_title)
        candidate_location = self.normalize(candidate.location)
        candidate_description = self.clean_description(candidate.raw_body)

        best_score = 0.0
        best_existing = None
        best_reason = None

        for existing in list_existing_jobs():
            existing_job_id = self.normalize(existing.get("job_id"))
            existing_client = self.normalize(existing.get("client_name"))
            existing_title = self.normalize(existing.get("job_title"))
            existing_location = self.normalize(existing.get("location"))
            existing_description = self.clean_description(existing.get("body"))

            # Rule 1: Exact job ID is the strongest duplicate signal.
            if (
                candidate_job_id
                and existing_job_id
                and candidate_job_id == existing_job_id
            ):
                return DuplicateResult(
                    is_duplicate=True,
                    matched_job_id=existing.get("job_id"),
                    matched_recruiter_email=existing.get("recruiter_email"),
                    similarity=1.0,
                    reason="Exact job ID match",
                )

            title_score = self.ratio(candidate_title, existing_title)
            client_score = self.ratio(candidate_client, existing_client)
            location_score = self.ratio(
                candidate_location,
                existing_location,
            )
            description_score = self.ratio(
                candidate_description,
                existing_description,
            )

            # Rule 2: Same named client and substantially similar job title.
            if (
                candidate_client
                and existing_client
                and client_score >= 0.95
                and title_score >= self.SIMILAR_TITLE_THRESHOLD
            ):
                combined = (client_score * 0.45) + (title_score * 0.55)

                if combined > best_score:
                    best_score = combined
                    best_existing = existing
                    best_reason = "Same client and similar job title"

                continue

            # Rule 3: Missing client/job ID requires strict agreement across
            # title, location, and description.
            if title_score < 0.90:
                continue

            combined = (
                title_score * 0.60
                + location_score * 0.15
                + description_score * 0.25
            )

            if (
                combined >= self.STRICT_COMBINED_THRESHOLD
                and description_score >= 0.72
                and combined > best_score
            ):
                best_score = combined
                best_existing = existing
                best_reason = (
                    "Very similar title, location, and job description"
                )

        if best_existing:
            return DuplicateResult(
                is_duplicate=True,
                matched_job_id=best_existing.get("job_id"),
                matched_recruiter_email=best_existing.get(
                    "recruiter_email"
                ),
                similarity=best_score,
                reason=best_reason,
            )

        return DuplicateResult(
            is_duplicate=False,
            similarity=best_score,
        )
