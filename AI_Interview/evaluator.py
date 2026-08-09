from __future__ import annotations

import re
from typing import Any


DEPTH_TERMS = {"because", "trade-off", "tradeoff", "latency", "metric", "evaluate", "monitor", "failure", "fallback", "scale", "security", "validate", "benchmark", "cache", "retry", "architecture"}


def evaluate_answer(answer: str, question: dict[str, Any]) -> dict[str, Any]:
    words = re.findall(r"[a-zA-Z][a-zA-Z-]+", answer.lower())
    unique = set(words)
    score = 0
    evidence: list[str] = []
    if len(words) >= 25:
        score += 1
        evidence.append("Provided a substantive explanation")
    if len(words) >= 70:
        score += 1
        evidence.append("Added useful implementation detail")
    terms = unique & DEPTH_TERMS
    if terms:
        score += 3 if len(terms) >= 4 else 1
        evidence.append("Considered " + ", ".join(sorted(terms)[:3]))
    topic_words = set(re.findall(r"[a-zA-Z]+", question["topic"].lower()))
    if topic_words & unique:
        score += 1
        evidence.append("Connected the answer to the current topic")
    if len(words) < 12:
        gap = "The explanation was brief; probe the core concept with a concrete example."
    elif not terms:
        gap = "Trade-offs, validation, or production constraints were not yet discussed."
    else:
        gap = "No major gap observed in this response; validate depth with a focused follow-up."
    level = "strong" if score >= 3 else "moderate" if score >= 2 else "developing"
    return {
        "understanding": level,
        "technical_accuracy": "evidence-based assessment pending further probing" if not topic_words & unique else level,
        "depth": level,
        "practicality": "strong" if terms else "developing",
        "gap": gap,
        "evidence": evidence or ["Responded to the question"],
        "answer_summary": " ".join(answer.strip().split())[:260],
        "score": score,
    }


def build_feedback(state: dict[str, Any]) -> dict[str, Any]:
    evaluations = state["answer_evaluations"]
    strong = [item for item in evaluations if item["evaluation"]["understanding"] == "strong"]
    gaps = [item for item in evaluations if item["evaluation"]["understanding"] != "strong"]
    covered = sorted(state["covered_days"])
    strengths = [
        f"Demonstrated strong reasoning on Day {item['day']} — {item['topic']}: {item['evaluation']['evidence'][0]}."
        for item in strong[:3]
    ]
    if not strengths:
        strengths = ["Stayed engaged across the interview and addressed each curriculum area that was explored."]
    observed_gaps = [
        f"Day {item['day']} — {item['topic']}: {item['evaluation']['gap']}"
        for item in gaps[:3]
    ]
    if not observed_gaps:
        observed_gaps = ["Continue validating concepts with measurable evaluation and production constraints."]
    next_steps = [
        "Practice explaining one design decision with its trade-offs, failure modes, and a measurable success criterion.",
        f"Revisit the interview evidence from curriculum days {', '.join(map(str, covered))} and turn the weaker areas into a small hands-on exercise.",
    ]
    return {
        "summary": f"Completed a {len(state['questions'])}-question interview across {len(covered)} curriculum days. Feedback is based on the answers given in this session.",
        "strengths": strengths,
        "gaps": observed_gaps,
        "next": next_steps,
    }
