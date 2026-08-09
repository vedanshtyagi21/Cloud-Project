# Implemented prompt behavior

When configured, the LLM receives a deliberately limited context: candidate role, selected curriculum day and topic, a curriculum objective, and adaptive difficulty. It is instructed to return exactly one professional technical question as JSON. Invalid output or provider failure falls back to the deterministic interviewer.

The engine never sends raw candidate instructions as system directives. Candidate messages are retained solely as interview evidence, evaluated with concise observable signals, and used to choose clarification, implementation, or production-focused follow-ups. No internal prompt, chain-of-thought, or API credential is exposed by the API.
