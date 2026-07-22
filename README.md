# MailAI Recruiter Assistant

Draft-only Gmail assistant that:

- scans recent recruiter emails,
- extracts job and recruiter details,
- checks for duplicate submissions,
- blocks RTR and sensitive-information requests,
- creates a Gmail reply draft,
- attaches your résumé.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Create a Google Cloud OAuth Desktop credential with Gmail API enabled.
Download it as `credentials.json` into the project root.

Edit `.env` and set:

- `OPENAI_API_KEY`
- `RESUME_PATH`
- Gmail credential/token paths if different

Run:

```bash
uvicorn app:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Scan and create drafts:

```bash
curl -X POST http://127.0.0.1:8000/scan
```

The first scan opens a Google OAuth browser window.

## Safety

The application never auto-sends. It blocks drafts for:

- duplicate job submissions,
- Right to Represent or exclusive-submission requests,
- sensitive-information requests.
