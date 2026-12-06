# ResolveIQ Offline Chatbot — Implementation Notes

## What is integrated

ResolveIQ now includes a conversational IT help assistant in the Employee portal and a floating assistant launcher throughout authenticated Employee, Support, and Admin workspaces.

The implementation is local-first:

- Python/FastAPI handles chat requests and stores conversations in the project's SQLite database.
- Existing local TF-IDF retrieval searches indexed PDF, DOCX, and TXT runbooks. Retrieved answers include local document/page references.
- Deterministic intent handlers support greetings, capability/help questions, ticket creation guidance, and ticket status lookup. Ticket status queries are scoped to the authenticated employee's own tickets.
- The frontend retains conversation history and provides answer-level helpful/not-helpful feedback.
- No hosted LLM, API key, external AI service, or network request is used by the chatbot.

## Reinforcement-learning component

The chatbot uses an **epsilon-greedy contextual multi-armed bandit** as an online reinforcement-learning component. For grounded knowledge-base replies, the policy selects one of three presentation actions:

1. `stepwise` — present runbook steps as an ordered checklist.
2. `quick_checks` — highlight the first few checks before referring to the complete runbook.
3. `detailed` — return the fuller retrieved runbook answer.

The context contains the detected technical topic and whether a grounded result was found. A thumbs-up adds reward `+1`; a thumbs-down adds reward `-1`. Action impressions and reward totals are persisted in `chatbot_policy_stats`, and the next decision uses the updated average reward with a small exploration probability (`epsilon = 0.12`).

This learns which answer-presentation strategy is more useful for a topic. It **does not train a new generative language model**, change the underlying runbooks, or guarantee that every response is correct. Answers remain grounded in the local knowledge base; when no good match exists, the chatbot asks for more context rather than inventing a fix.

## API routes

All routes require the existing ResolveIQ Bearer token:

- `POST /api/v1/chatbot/message` — send a message and receive a local answer.
- `GET /api/v1/chatbot/conversations` — list the signed-in user's conversations.
- `GET /api/v1/chatbot/conversations/{conversation_id}` — load one of that user's conversations.
- `POST /api/v1/chatbot/feedback` — record a positive or negative response rating.
- `GET /api/v1/chatbot/learning-stats` — show reply and feedback metrics.

The chatbot tables are created idempotently when the backend starts, so the pre-existing SQLite database is migrated without deleting tickets or knowledge-base records.

## Run

Start ResolveIQ as usual using `scripts\\start.bat` on Windows or the existing two-terminal backend/frontend workflow. Sign in, open **ResolveIQ Chatbot** in the Employee sidebar, or use the floating chat icon in another authenticated workspace.

A user must rate assistant replies with 👍 or 👎 for the response-style policy to learn from feedback. Without ratings, the assistant continues to use its safe default strategy.

## Speech note

The delivered chat UI accepts typed natural-language messages. It intentionally does not depend on browser cloud speech recognition. Fully offline microphone transcription would require packaging a local speech-recognition model and its runtime separately.
