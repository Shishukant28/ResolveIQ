# REST API Documentation — ResolveIQ AI

Base URL: `http://127.0.0.1:8000/api/v1`

## 1. Authentication & Metadata
- `GET /api/v1/health` — Returns service health and confirms `external_apis_used: false`.
- `POST /api/v1/auth/register` — Registers a new Employee account (`full_name`, `email`, `password`, `department_id`).
- `POST /api/v1/auth/login` — Authenticates user and validates `portal_type` (`employee` vs `technical`).
- `GET /api/v1/auth/me` — Returns current authenticated user profile.
- `GET /api/v1/meta/options` — Returns categories, subcategories, departments, support agents, and SLA policies.

## 2. Tickets & NLP Triage
- `POST /api/v1/tickets/analyze-preview` — Executes real-time NLP pre-submission analysis (classification, priority, sentiment, NER, duplicates, RAG suggestions).
- `POST /api/v1/tickets` — Creates a new ticket, persists AI predictions, computes SLA deadlines, and logs initial lifecycle events.
- `GET /api/v1/tickets` — Lists tickets with filters (`status`, `priority`, `category`, `department`, `assigned`, `search`).
- `GET /api/v1/tickets/{id}` — Returns full ticket details, comments (internal notes filtered for employees), events, duplicates, and AI suggestions.
- `PATCH /api/v1/tickets/{id}` — Updates status, assigned agent, priority (with mandatory reason), escalation flag, or resolution notes.
- `POST /api/v1/tickets/{id}/comments` — Adds a public reply or internal investigation note (`is_internal`).
- `POST /api/v1/tickets/{id}/feedback` — Submits 1–5 star employee resolution rating and closes the ticket.
- `POST /api/v1/tickets/{id}/duplicates` — Marks a duplicate suggestion as `LINKED`, `MERGED`, or `IGNORED`.

## 3. Knowledge Base & RAG Assistant
- `GET /api/v1/knowledge/documents` — Lists all active indexed knowledge base runbooks.
- `POST /api/v1/knowledge/upload` — Ingests and chunks a new `.txt`, `.pdf`, or `.docx` runbook.
- `POST /api/v1/knowledge/ask` — Executes hybrid TF-IDF + lemma overlap RAG retrieval and returns grounded answer with page citations.

## 4. Analytics, Reports & Administration
- `GET /api/v1/analytics/dashboard` — Returns KPI aggregates and chart series.
- `GET /api/v1/analytics/reports/{report_type}?format=pdf|xlsx` — Generates and downloads live PDF or Excel reports.
- `GET /api/v1/admin/overview` — Returns users, roles, departments, categories, SLA policies, model registry, and audit logs.
- `PATCH /api/v1/admin/sla/{id}` — Updates response and resolution minutes for an SLA policy.
- `PATCH /api/v1/admin/users/{id}` — Activates or deactivates a user account.
