from typing import Any, Optional

from pydantic import BaseModel, Field, model_validator


class InterviewRequest(BaseModel):
    sessionId: str = Field(min_length=3, max_length=100, pattern=r"^[A-Za-z0-9_-]+$")
    candidate: Optional[dict[str, Any]] = None
    message: Optional[str] = Field(default=None, max_length=8000)

    @model_validator(mode="after")
    def request_shape_is_valid(self):
        if self.candidate is None and self.message is None:
            raise ValueError("Provide candidate to start an interview or message for an active session.")
        if self.candidate is not None and self.message is not None:
            raise ValueError("A request must start an interview or submit one answer, not both.")
        if self.message is not None and not self.message.strip():
            raise ValueError("message must not be empty.")
        return self


class Feedback(BaseModel):
    summary: str
    strengths: list[str]
    gaps: list[str]
    next: list[str]


class InterviewResponse(BaseModel):
    reply: str
    done: bool
    feedback: Optional[Feedback] = None
