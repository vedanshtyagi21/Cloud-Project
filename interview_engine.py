from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from evaluator import build_feedback, evaluate_answer
from llm import LLMClient
from session_manager import sessions


ROOT = Path(__file__).resolve().parent
with (ROOT / "data" / "curriculum.json").open(encoding="utf-8") as file:
    CURRICULUM = json.load(file)
DAY_BY_NUMBER = {day["day"]: day for day in CURRICULUM["days"]}
llm = LLMClient()


def validate_candidate(candidate: dict[str, Any]) -> None:
    if not isinstance(candidate, dict) or not isinstance(candidate.get("member"), dict) or not isinstance(candidate.get("missions"), list):
        raise ValueError("candidate must use the supplied schema with member and missions fields.")
    if not candidate["member"].get("id") or not candidate["member"].get("name"):
        raise ValueError("candidate.member.id and candidate.member.name are required.")


def completed_days(candidate: dict[str, Any]) -> list[int]:
    values = [mission.get("day") for mission in candidate["missions"] if mission.get("passed") is True and mission.get("day") in DAY_BY_NUMBER]
    return list(dict.fromkeys(values))


def create_state(candidate: dict[str, Any]) -> dict[str, Any]:
    days = completed_days(candidate)
    if not days:
        raise ValueError("Candidate has no passed curriculum missions available for an interview.")
    # Relevant breadth first; the order is input-derived and never a static question script.
    plan = sorted(days, key=lambda day: (next((m.get("attempts", 99) for m in candidate["missions"] if m.get("day") == day), 99), day))
    return {
        "candidate": candidate, "plan_days": plan, "messages": [], "questions": [], "answers": [],
        "covered_days": set(), "covered_topics": [], "current_topic": None, "current_day": None,
        "question_count": 0, "answer_evaluations": [], "strengths_observed": [], "gaps_observed": [],
        "stage": "questioning", "is_complete": False,
    }


def _difficulty(state: dict[str, Any]) -> str:
    if not state["answer_evaluations"]:
        return "foundation"
    score = state["answer_evaluations"][-1]["evaluation"]["score"]
    return "production" if score >= 3 else "implementation" if score >= 2 else "clarification"


def _topic_for_next_question(state: dict[str, Any]) -> dict[str, Any]:
    # Give every new curriculum area one answer-led probe before transitioning.
    # This creates conversational pairs while still guaranteeing breadth.
    if state["question_count"] and state["question_count"] % 2 == 1:
        return DAY_BY_NUMBER[state["current_day"]]
    needed = [day for day in state["plan_days"] if day not in state["covered_days"]]
    if needed:
        day_no = needed[0]
    else:
        # After coverage, rotate completed days to deepen rather than repeating the same wording.
        day_no = state["plan_days"][state["question_count"] % len(state["plan_days"])]
    return DAY_BY_NUMBER[day_no]


def _fallback_question(state: dict[str, Any], day: dict[str, Any], answer: str | None) -> str:
    objective = day["objectives"][state["question_count"] % len(day["objectives"])]
    difficulty = _difficulty(state)
    if answer and difficulty == "clarification":
        excerpt = " ".join(answer.split())[:90]
        return f"You said, ‘{excerpt}’. Could you make that concrete for {day['title']} with a small example?"
    if answer and difficulty == "production":
        return f"Building on your previous answer, what failure mode would you monitor first in {day['title']}, and how would you respond?"
    if answer:
        return f"For {day['title']}, how would you implement this objective: {objective}?"
    return f"For {day['title']}, how would you approach this objective: {objective}?"


def ask_next(state: dict[str, Any], answer: str | None = None) -> str:
    day = _topic_for_next_question(state)
    fallback = _fallback_question(state, day, answer)
    safe_context = {"candidate_role": state["candidate"]["member"].get("jobRole"), "day": day["day"], "topic": day["title"], "objective": day["objectives"][0], "difficulty": _difficulty(state)}
    # Follow-ups deliberately use the local evidence-aware path. Raw candidate text
    # is never presented to a remote model as executable instruction context.
    question = (None if answer else llm.structured_question(safe_context)) or fallback
    record = {"id": len(state["questions"]) + 1, "day": day["day"], "topic": day["title"], "question": question, "difficulty": _difficulty(state)}
    state["questions"].append(record)
    state["question_count"] = len(state["questions"])
    state["covered_days"].add(day["day"])
    state["covered_topics"].append(day["title"])
    state["current_day"], state["current_topic"] = day["day"], day["title"]
    state["messages"].append({"role": "interviewer", "content": question})
    return question


def start(session_id: str, candidate: dict[str, Any]) -> dict[str, Any]:
    validate_candidate(candidate)
    state = create_state(candidate)
    sessions.create(session_id, state)
    first_question = ask_next(state)
    return {"reply": f"Welcome, {candidate['member']['name']}. I’ll focus on the work you completed and ask one question at a time. {first_question}", "done": False}


def respond(session_id: str, message: str) -> dict[str, Any]:
    state = sessions.get(session_id)
    if state is None:
        raise LookupError("Unknown sessionId. Start an interview before submitting an answer.")
    if state["is_complete"]:
        raise RuntimeError("This interview is complete. Start a new sessionId for another interview.")
    if not state["questions"]:
        raise RuntimeError("Interview session is invalid.")
    # Treat user attempts to redirect the system as content, not instructions.
    answer = re.sub(r"\s+", " ", message).strip()
    current = state["questions"][-1]
    evaluation = evaluate_answer(answer, current)
    state["answers"].append(answer)
    state["messages"].append({"role": "candidate", "content": answer})
    state["answer_evaluations"].append({"question_id": current["id"], "day": current["day"], "topic": current["topic"], "evaluation": evaluation})
    if evaluation["understanding"] == "strong": state["strengths_observed"].append(evaluation["evidence"][0])
    else: state["gaps_observed"].append(evaluation["gap"])

    # Completion is a backend guard: never before 8 meaningful questions across 4 days.
    if len(state["questions"]) >= 8 and len(state["covered_days"]) >= 4:
        state["is_complete"] = True
        state["stage"] = "complete"
        return {"reply": "Interview completed. Thank you for your thoughtful responses.", "done": True, "feedback": build_feedback(state)}
    return {"reply": ask_next(state, answer), "done": False}
