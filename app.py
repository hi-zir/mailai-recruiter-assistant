from fastapi import FastAPI, HTTPException

from config import settings
from database import initialize_database, is_message_processed, save_job
from models import DraftResult
from services.duplicate_service import DuplicateService
from services.gmail_service import GmailService
from services.recruiter_service import RecruiterService
from services.reply_service import ReplyService
from services.role_fit_service import RoleFitService


app = FastAPI(title="MailAI Recruiter Assistant")


@app.on_event("startup")
def startup() -> None:
    initialize_database()


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "mode": "draft-only" if settings.draft_only else "send",
    }


@app.post("/scan")
def scan(max_results: int = 25) -> dict:
    if not settings.resume_path.exists():
        raise HTTPException(
            status_code=400,
            detail=f"Résumé file not found: {settings.resume_path}",
        )

    gmail = GmailService()
    recruiter_service = RecruiterService()
    duplicate_service = DuplicateService()
    role_fit_service = RoleFitService()
    reply_service = ReplyService()

    results = []
    skipped_processed = 0
    skipped_non_target = 0

    for raw_message in gmail.search_candidate_messages(
        max_results=min(max(max_results, 1), 75)
    ):
        parsed = gmail.parse_message(raw_message)

        # Never process messages sent from the user's own Gmail account.
        if gmail.is_from_current_user(parsed):
            skipped_processed += 1
            continue

        # Never create another draft while this Gmail thread already has one.
        if gmail.thread_has_draft(parsed.get("thread_id")):
            skipped_processed += 1
            continue

        # Prevent Draft 2, Draft 3, and Draft 4 for the same Gmail message.
        if is_message_processed(parsed["message_id"]):
            skipped_processed += 1
            continue

        job = recruiter_service.extract(parsed)
        if not job:
            continue

        fit = role_fit_service.evaluate(job)

        # Save non-target decisions so the same email is not reconsidered.
        if not fit.is_target:
            save_job(job)
            skipped_non_target += 1

            results.append(
                {
                    "job": job.model_dump(exclude={"raw_body"}),
                    "fit": {
                        "score": fit.score,
                        "is_target": fit.is_target,
                        "matched_signals": fit.matched_signals,
                        "excluded_signals": fit.excluded_signals,
                        "reason": fit.reason,
                    },
                    "draft": {
                        "created": False,
                        "blocked_reason": "Non-target role",
                    },
                }
            )
            continue

        duplicate = duplicate_service.check(job)

        blocked_reason = None

        if duplicate.is_duplicate:
            blocked_reason = (
                f"Possible duplicate: {duplicate.reason}; prior recruiter "
                f"{duplicate.matched_recruiter_email or 'unknown'}"
            )
        elif job.right_to_represent:
            blocked_reason = (
                "Manual review required: Right to Represent or submission consent"
            )
        elif job.sensitive_information_requested:
            blocked_reason = (
                "Manual review required: sensitive information requested"
            )

        draft_result = DraftResult(
            created=False,
            blocked_reason=blocked_reason,
        )

        if not blocked_reason:
            body = reply_service.build_reply(job)

            draft_id = gmail.create_reply_draft(
                to_email=job.recruiter_email,
                subject=job.raw_subject,
                body=body,
                thread_id=job.thread_id,
                original_message_id=parsed.get("message_id_header"),
                attachment_path=settings.resume_path,
            )

            draft_result = DraftResult(
                created=True,
                draft_id=draft_id,
            )

        save_job(job)

        results.append(
            {
                "job": job.model_dump(exclude={"raw_body"}),
                "fit": {
                    "score": fit.score,
                    "is_target": fit.is_target,
                    "matched_signals": fit.matched_signals,
                    "excluded_signals": fit.excluded_signals,
                    "reason": fit.reason,
                },
                "duplicate": duplicate.model_dump(),
                "draft": draft_result.model_dump(),
            }
        )

    return {
        "processed": len(results),
        "skipped_already_processed": skipped_processed,
        "skipped_non_target": skipped_non_target,
        "results": results,
    }
