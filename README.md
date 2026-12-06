# ResolveIQ AI
**Design and Development of an Intelligent IT Service Desk and Enterprise Knowledge Management System Using Natural Language Processing, Machine Learning and Artificial Intelligence**

> *"Understand Issues. Resolve Faster. Work Smarter."*  
> **Academic Context:** MCA (Artificial Intelligence & Machine Learning) — MAI-306 NLP Minor Project

---

## 1. Project Introduction
**ResolveIQ AI** is a full-stack, production-grade Enterprise IT Service Management (ITSM) and Knowledge Management Platform. It empowers corporate employees to submit technical complaints in natural language and equips technical support teams with automated NLP triage, multi-model classification, hybrid ITIL priority prediction, named entity recognition (NER), duplicate incident detection, SLA countdown management, and a local Retrieval-Augmented Generation (RAG) Knowledge Assistant.

## 2. Problem Statement
Enterprise IT service desks frequently suffer from manual ticket misrouting, delayed triage of critical cybersecurity or infrastructure outages, duplicate incident submissions, and fragmented troubleshooting runbooks. Traditional cloud-LLM wrappers introduce data privacy risks, recurring API costs, and runtime internet dependencies. Organizations require a 100% locally hosted, deterministic, and explainable NLP/ML service desk platform.

## 3. Objectives
1. Provide **strictly separated dual portals** (*Employee Portal* vs. *Technical Support Portal*) backed by cryptographic JWT authentication and RBAC.
2. Automatically classify incoming complaints into **8 IT categories** and **32 subcategories** using local `scikit-learn` TF-IDF + Linear SVM, Logistic Regression, and Multinomial Naive Bayes models.
3. Recommend incident priorities (**P1–P4**) by combining machine learning probabilities with transparent ITIL business rules while decoupling emotional sentiment from technical urgency.
4. Extract **7 classes of technical entities** (devices, software, OS, error codes, network indicators, timestamps, departments) and generate concise extractive summaries.
5. Detect duplicate open tickets using TF-IDF cosine similarity and allow support agents to link, merge, or ignore matches.
6. Ingest local `.pdf`, `.docx`, and `.txt` troubleshooting runbooks into a chunked knowledge base and answer questions with grounded page-level citations.
7. Calculate real-time SLA deadlines (`ON_TRACK`, `AT_RISK`, `BREACHED`, `MET`) and export live **PDF** (`ReportLab`) and **Excel** (`openpyxl`) operational reports.

## 4. Key Features
- **Apple macOS/iOS-Inspired Glassmorphism UI:** Frosted translucent dark/light surfaces, smooth transitions, and responsive layouts across desktop, tablet, and mobile viewports.
- **100% Offline / Zero-External-API Execution:** No OpenAI, Gemini, Claude, Groq, Firebase, or Supabase dependencies.
- **Conversational ResolveIQ Chatbot:** Natural-language IT help, local runbook citations, authenticated ticket-status lookup, conversation history, and answer-level feedback.
- **Feedback-Driven Online Learning:** A SQLite-persisted contextual multi-armed bandit learns which grounded answer format (stepwise, quick checks, or detailed) users find more helpful.
- **29 Complete UI Pages** across Public, Employee, Technical Support, and Administrator portals.
- **20 SQLite Tables (17 core + 3 chatbot learning/history tables)** (with SQLAlchemy 2.0 ORM models ready for PostgreSQL).

## 5. Technology Stack
- **Frontend:** React 18, TypeScript, Vite 5, Tailwind CSS, Framer Motion, Recharts, Lucide React, React Router v6, React Hook Form, Zod.
- **Backend:** Python 3.10+, FastAPI, SQLAlchemy 2.0, Pydantic v2, PBKDF2-HMAC-SHA256 password hashing, HS256 JWT authentication.
- **Database:** SQLite (`backend/resolveiq.db`) by default; PostgreSQL compatible via `DATABASE_URL`.
- **NLP & Machine Learning:** `scikit-learn` (`TfidfVectorizer`, `MultinomialNB`, Sparse `LogisticRegression`, Sparse `LinearSVM`), `scipy`, `numpy`, custom technical NER & preprocessor, `pypdf`, `python-docx`.
- **Reporting & QA:** `ReportLab` (PDF), `openpyxl` (Excel), `unittest` / `pytest` (18 acceptance tests).

## 6. System Architecture
```
+-------------------------------------------------------------------------+
|                   REACT + TYPESCRIPT + TAILWIND FRONTEND                |
|  [Public Landing/Auth] [Employee Portal] [Support Workspace] [Admin UI] |
+------------------------------------+------------------------------------+
                                     | REST JSON API (JWT Bearer Auth)
+------------------------------------v------------------------------------+
|                        FASTAPI BACKEND APPLICATION                      |
|  [Auth & RBAC Guard] [Ticket Workflow Engine] [SLA Engine] [Reporting]  |
+-----------------+----------------------------------+--------------------+
                  |                                  |
+-----------------v----------------+  +--------------v--------------------+
|       LOCAL NLP / ML ENGINE      |  |   RELATIONAL DATA & STORAGE LAYER |
| - Technical Preprocessor & Lemma |  | - SQLite (17 Relational Tables)   |
| - NB / Logistic Reg / Linear SVM |  | - Local KB Runbooks (PDF/DOCX/TXT)|
| - Hybrid Priority + Sentiment    |  | - Generated PDF & Excel Reports   |
| - 7-Class NER & TF-IDF RAG       |  | - ML Artifacts (ml/artifacts/)    |
+----------------------------------+  +-----------------------------------+
```

## 7. Folder Structure
```text
ResolveIQ-AI/
├── frontend/               # React + TypeScript + Vite + Tailwind CSS client (29 pages)
├── backend/                # FastAPI application, 17-table SQLite DB, AI engine, tests
├── ml/                     # Training corpus (480 samples), training scripts & .pkl artifacts
├── knowledge_base/         # Local PDF, DOCX, and TXT troubleshooting runbooks (KB-001..KB-006)
├── storage/                # Sanitized ticket uploads & exported PDF/Excel reports
├── docs/                   # SRS, Architecture, DB Design, API Docs, AI Docs, User Guide
├── scripts/                # Windows 11 batch scripts (setup.bat, start.bat, stop.bat) & seeder
├── .env.example            # Environment variable template
├── .gitignore              # Git exclusion rules
└── README.md               # Master project documentation
```

## 8. Prerequisites
- **Operating System:** Windows 11 (or Windows 10 / macOS / Linux)
- **Python:** Python 3.10, 3.11, or 3.12 (with `pip` and `venv`)
- **Node.js:** Node.js 18+ LTS and `npm`
- **IDE:** Visual Studio Code

## 9. Installation Instructions
Extract `ResolveIQ-AI-Complete.zip` to your local workspace and run the automated setup script or manual commands below.

## 10. Windows 11 One-Click Setup Instructions
1. Open Command Prompt or PowerShell inside the `ResolveIQ-AI` folder.
2. Run:
   ```bat
   scripts\setup.bat
   ```
   This script verifies Python and Node.js, creates `backend\venv`, installs Python and npm dependencies, trains the local NLP models, builds and indexes the 6 local Knowledge Base documents, and seeds `backend\resolveiq.db`.

## 11. VS Code Setup Instructions
1. Launch **Visual Studio Code** and click **File -> Open Folder... -> `ResolveIQ-AI`**.
2. Open the integrated terminal (`Ctrl + \``) and run `scripts\setup.bat` (or `scripts\start.bat`).
3. Recommended VS Code Extensions: *Python (Microsoft)*, *Pylance*, *Tailwind CSS IntelliSense*, *ES7+ React/Redux/React-Native snippets*.

## 12. How to Run the Application
- **Automated Windows Launch:**
  ```bat
  scripts\start.bat
  ```
- **Manual Two-Terminal Launch:**
  - **Terminal 1 (Backend):**
    ```powershell
    cd backend
    .\venv\Scripts\activate
    uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
    ```
  - **Terminal 2 (Frontend):**
    ```powershell
    cd frontend
    npm run dev
    ```
- **Frontend URL:** `http://127.0.0.1:5173`
- **Backend API & Swagger Docs:** `http://127.0.0.1:8000/docs`
- **Stop Services:** Run `scripts\stop.bat`.

## 13. Demo Login Credentials (Local Development Only)
| Portal Entry Point | Role | Email | Password |
| :--- | :--- | :--- | :--- |
| **Employee Portal** | Employee | `employee@resolveiq.local` | `Employee@123` |
| **Employee Portal** | Employee | `priya.sharma@resolveiq.local` | `Employee@123` |
| **Technical Support Portal** | Support Agent | `support@resolveiq.local` | `Support@123` |
| **Technical Support Portal** | Support Agent (NetSec) | `rohan.verma@resolveiq.local` | `Support@123` |
| **Technical Support Portal** | Technical Team Lead | `lead@resolveiq.local` | `Lead@12345` |
| **Technical Support Portal** | Administrator | `admin@resolveiq.local` | `Admin@12345` |

## 14. Database Setup & Re-Seeding
The SQLite database (`backend/resolveiq.db`) comes pre-initialized and seeded. To reset and re-seed 18 demo accounts, 6 KB runbooks, and 55 realistic tickets at any time:
```powershell
python scripts/seed_database.py
```

## 15. NLP Model Setup & Retraining
Pre-trained `.pkl` model artifacts are included in `ml/artifacts/`. To retrain and evaluate all models (`Multinomial Naive Bayes`, `Logistic Regression`, `Linear SVM`, and `Priority Hybrid Classifier`):
```powershell
python ml/training/train_models.py
python ml/evaluation/evaluate_models.py
```

## 16. Testing Instructions (18 Acceptance Scenarios)
Run the automated 18-scenario acceptance test suite:
```powershell
python -m unittest backend/tests/test_acceptance.py -v
```

Run the offline chatbot regression tests as well:
```powershell
python -m unittest backend/tests/test_chatbot.py -v
```

## 17. Interface & Portal Screenshots Guide
- **Landing & Portal Selector (`/` & `/login-selection`):** Dual-card glassmorphic entry separating Employee and Technical Support workflows.
- **Employee Portal (`/employee/dashboard` & `/employee/raise-complaint`):** Live KPI counters, real-time NLP pre-submission preview, user category/priority override, and the conversational ResolveIQ Chatbot.
- **Technical Support Workspace (`/support/dashboard` & `/support/investigate/:id`):** Unassigned queue claiming, AI confidence breakdown, 7-class NER tags, TF-IDF duplicate linking/merging, internal notes, SLA countdowns, and PDF/Excel report exports.
- **Admin Governance Console (`/admin/dashboard`):** User/role activation, department/category management, interactive SLA policy editor, AI Model Registry benchmarks, and immutable security audit logs.

## 18. Known Limitations
1. **Grounded Extractive RAG vs. Generative Foundation LLM:** To guarantee 100% offline execution on standard student laptops without requiring a dedicated GPU or paid API keys, the RAG Knowledge Assistant synthesizes answers directly from retrieved document chunks with exact page citations.
2. **Digital Text PDFs:** `pypdf` extracts embedded text from digital PDFs; scanned image-only PDFs require OCR preprocessing.

## 19. Offline Chatbot
- Open **ResolveIQ Chatbot** from the Employee sidebar, or use the floating chat launcher in authenticated Employee, Support, and Admin pages.
- Ask normal-language troubleshooting questions; answers are retrieved from local PDF/DOCX/TXT runbooks and include document/page citations.
- Ask “my ticket status” to view tickets belonging to your signed-in employee account, or ask how to raise a new ticket.
- Rate individual grounded replies with 👍/👎. A contextual epsilon-greedy bandit updates its per-topic action rewards in SQLite and learns whether stepwise, quick-check, or detailed answer formatting works better.
- The chatbot does not train a generative LLM or invent missing runbook content. When local evidence is weak, it asks for more details. All chatbot processing and data storage are local.
- See `docs/CHATBOT_IMPLEMENTATION.md` for the API routes, learning design, and implementation details.

## 20. Future Scope
- Optional local Ollama (`llama3.2:3b`) generative adapter toggle.
- WebSocket live presence indicators for multi-agent collaborative ticket editing.
- Automated email/webhook ingestion listener for incoming enterprise alerts.
