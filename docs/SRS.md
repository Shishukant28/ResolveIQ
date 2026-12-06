# Software Requirements Specification (SRS) — ResolveIQ AI

## 1. Introduction & Purpose
This document specifies the functional and non-functional requirements for **ResolveIQ AI**, developed for the MCA (AI & ML) MAI-306 Natural Language Processing Minor Project.

## 2. User Classes and Characteristics
1. **Employee:** Submits IT complaints in natural language, reviews AI triage suggestions, tracks ticket progress, queries the RAG Knowledge Assistant, and submits 1–5 star resolution feedback.
2. **Support Agent:** Claims unassigned tickets, investigates technical issues using AI diagnostics and runbook suggestions, posts internal or public notes, links/merges duplicate tickets, and resolves incidents.
3. **Technical Team Lead:** Monitors SLA compliance, handles escalated P1/P2 incidents, and exports operational PDF and Excel reports.
4. **Administrator:** Governs users, roles, departments, categories, SLA policies, AI model registry, and security audit logs.

## 3. Functional Requirements (FR-01 to FR-10)
- **FR-01 Dual-Portal Authentication:** Separate login flows for Employees and Technical Staff with backend role verification (`HTTP 403` on unauthorized portal access).
- **FR-02 Complaint Creation & Override:** Real-time NLP preview with employee override capability.
- **FR-03 Multi-Model NLP Classification:** 8-class categorization comparing Multinomial NB, Logistic Regression, and Linear SVM.
- **FR-04 Hybrid Priority Prediction:** Combines ML probabilities with ITIL business rules; decouples negative sentiment from P1 severity.
- **FR-05 Technical NER & Summarization:** Extracts devices, software, OS, error codes, network indicators, dates/times, and departments.
- **FR-06 Duplicate Detection:** TF-IDF cosine similarity search over active tickets with manual Link/Merge/Ignore controls.
- **FR-07 Local Knowledge Base & RAG:** Local PDF/DOCX/TXT chunking and hybrid retrieval with page citations and refusal on ungrounded queries.
- **FR-08 SLA Management Engine:** Backend deadline computation (`P1`: 15m/4h, `P2`: 1h/8h, `P3`: 4h/24h, `P4`: 8h/72h) and breach tracking.
- **FR-09 Administration Console:** Full governance over users, roles, departments, categories, SLA policies, and audit logs.
- **FR-10 Analytics & Reporting:** Recharts dashboards and live ReportLab PDF / openpyxl Excel report generation.

## 4. Non-Functional Requirements
- **NFR-01 Zero External API Policy:** 100% offline local inference and persistence.
- **NFR-02 Security:** PBKDF2-HMAC-SHA256 (260,000 iterations) password hashing, HS256 JWT tokens, sliding-window rate limiting, and file extension sanitization.
- **NFR-03 Responsiveness:** Full usability from 360px mobile screens to 4K desktop displays with reduced-motion support.
