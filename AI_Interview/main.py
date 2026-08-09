from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()
from agent import respond, start
from models import InterviewRequest, InterviewResponse

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="ABTalks AI Interview Agent", version="1.0.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "ABTalks AI Interviewer"}


@app.post("/api/interview", response_model=InterviewResponse)
def interview(request: InterviewRequest):
    try:
        if request.candidate is not None:
            return start(request.sessionId, request.candidate)
        return respond(request.sessionId, request.message or "")
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except Exception:
        raise HTTPException(status_code=503, detail="The interviewer is temporarily unavailable. Please retry.") from None
