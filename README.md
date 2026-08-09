# ABTalks AI Interview Agent

A local, hackathon-ready FastAPI interviewer that bases each technical interview on the supplied 31-day curriculum and a candidate's actual mission record. It keeps state by `sessionId`, follows up on answer evidence, adapts depth, and cannot finish before eight technical questions across four curriculum days.

## Run

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

If `python` is not on your PATH, invoke the environment directly after creating it:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`; API documentation is at `/docs`.

## API

`POST /api/interview` starts with `{ "sessionId": "abc-123", "candidate": { ... } }`, then continues with `{ "sessionId": "abc-123", "message": "candidate answer" }`. See `technical-spec.md` for the authoritative contract.

`GET /api/health` returns service status. The optional `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `MODEL_NAME` enable OpenAI-compatible question generation; without them the safe adaptive local engine remains fully usable.

## Design

Candidate missions select the interview plan. Question records, answer evaluations, coverage, history, current topic, and completion state live in memory. The backend—not the model—enforces question and curriculum-day minimums. Final feedback aggregates only evidence recorded from the candidate's answers.
