from dataclasses import dataclass

from models import RecruiterJob


@dataclass
class RoleFitResult:
    score: int
    is_target: bool
    matched_signals: list[str]
    excluded_signals: list[str]
    reason: str


class RoleFitService:
    """
    Evaluate whether a recruiter email matches Al's target roles.

    Role titles receive stronger scores than skills mentioned only in the
    description. Exclusions are checked only against the title and subject,
    preventing certification names from incorrectly excluding a role.
    """

    TITLE_SIGNALS = {
        "data engineer": 70,
        "big data engineer": 75,
        "hadoop engineer": 70,
        "spark developer": 70,
        "pyspark developer": 70,
        "spark engineer": 70,
        "machine learning engineer": 70,
        "ml engineer": 70,
        "ai engineer": 65,
        "backend engineer": 60,
        "openshift developer": 80,
        "openshift engineer": 80,
        "openshift platform engineer": 85,
        "openshift application developer": 85,
        "red hat openshift": 75,
    }

    BODY_SIGNALS = {
        "spark": 15,
        "pyspark": 20,
        "scala": 15,
        "hadoop": 15,
        "kafka": 10,
        "python": 8,
        "etl": 10,
        "data pipeline": 15,
        "data ingestion": 10,
        "data warehouse": 10,
        "databricks": 15,
        "openshift": 25,
        "ocp": 20,
        "kubernetes": 12,
        "docker": 8,
        "helm": 10,
        "gitops": 10,
        "argo cd": 10,
        "argocd": 10,
        "tekton": 10,
    }

    HARD_EXCLUSIONS = {
        "solution architect",
        "enterprise architect",
        "pre-sales architect",
        "presales architect",
        "sales engineer",
        "splunk architect",
    }

    SOFT_EXCLUSIONS = {
        "data architect",
        "technology architect",
        "java developer",
        "ansible automation engineer",
        "ansible engineer",
        "devops engineer",
    }

    OPENSHIFT_SIGNALS = {
        "openshift",
        "ocp",
        "red hat openshift",
    }

    def evaluate(self, job: RecruiterJob) -> RoleFitResult:
        title_text = " ".join(
            [
                job.job_title or "",
                job.raw_subject or "",
            ]
        ).lower()

        body_text = " ".join(
            [
                job.raw_body[:8000] or "",
                " ".join(job.required_skills),
            ]
        ).lower()

        matched: list[str] = []
        score = 0

        for signal, points in self.TITLE_SIGNALS.items():
            if signal in title_text:
                matched.append(signal)
                score += points

        for signal, points in self.BODY_SIGNALS.items():
            if signal in body_text:
                matched.append(signal)
                score += points

        hard_excluded = [
            signal
            for signal in self.HARD_EXCLUSIONS
            if signal in title_text
        ]

        if hard_excluded:
            return RoleFitResult(
                score=0,
                is_target=False,
                matched_signals=matched,
                excluded_signals=hard_excluded,
                reason="Excluded architect, sales, or pre-sales role",
            )

        openshift_present = any(
            signal in title_text or signal in body_text
            for signal in self.OPENSHIFT_SIGNALS
        )

        soft_excluded = [
            signal
            for signal in self.SOFT_EXCLUSIONS
            if signal in title_text
        ]

        # OpenShift engineering roles remain eligible even when their titles
        # contain DevOps or platform terminology.
        if soft_excluded and not openshift_present:
            score -= 50

        score = max(0, min(score, 100))
        is_target = score >= 60

        if is_target:
            reason = "Strong match to the configured target roles and skills"
        elif openshift_present:
            reason = (
                "OpenShift is present, but the role lacks enough hands-on "
                "developer or engineering signals"
            )
        else:
            reason = "Role does not meet the minimum target-fit score"

        return RoleFitResult(
            score=score,
            is_target=is_target,
            matched_signals=list(dict.fromkeys(matched)),
            excluded_signals=soft_excluded,
            reason=reason,
        )
