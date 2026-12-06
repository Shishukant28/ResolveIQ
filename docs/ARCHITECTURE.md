# System Architecture & Design — ResolveIQ AI

## 1. Layered Architectural Pattern
ResolveIQ AI follows a strict 5-layer modular architecture:
1. **Presentation Layer (`frontend/`):** React 18 + TypeScript + Tailwind CSS glassmorphic SPA with role-protected routes.
2. **REST API Gateway Layer (`backend/app/main.py`):** FastAPI / ASGI dispatcher handling CORS, rate limiting, and JWT bearer authentication.
3. **Business Service Layer (`backend/app/services/`):** Encapsulates ticket state transitions (`OPEN -> ASSIGNED -> IN_PROGRESS -> PENDING_USER -> RESOLVED -> CLOSED`), SLA calculations, and RBAC checks.
4. **Local AI & NLP Layer (`backend/app/ai_engine/` & `ml/`):** Technical preprocessor, TF-IDF vectorizer, Multinomial NB, Logistic Regression, Linear SVM, 7-class regex+NLP NER, extractive summarizer, duplicate detector, and hybrid RAG engine.
5. **Data Persistence & Storage Layer (`backend/app/database/` & `storage/`):** Transactional SQLite database (`resolveiq.db`) with 17 relational tables and controlled local directories for KB documents and reports.

## 2. Use-Case Diagram (Textual Specification)
```
[Employee] ----> (Register / Login to Employee Portal)
[Employee] ----> (Raise IT Complaint with Live NLP Triage & Override)
[Employee] ----> (Ask AI Knowledge Assistant with Page Citations)
[Employee] ----> (Track Ticket Timeline & Submit 5-Star Feedback)

[Support Agent] ----> (Login to Technical Support Portal)
[Support Agent] ----> (Claim Unassigned Ticket & Update Lifecycle Status)
[Support Agent] ----> (Review AI Entities, Link/Merge Duplicates & Add Internal Notes)

[Team Lead / Admin] ----> (Monitor SLA Breaches & Export PDF/Excel Reports)
[Administrator]     ----> (Manage Users, Roles, Departments, Categories, SLAs & Audit Logs)
```
