# ResolveIQ AI

<p align="center">
  <strong>An intelligent, local-first IT service desk and enterprise knowledge assistant</strong><br />
  <em>Design and Development using Natural Language Processing, Machine Learning and Artificial Intelligence</em>
</p>

<p align="center">
  <a href="https://github.com/Shishukant28/ResolveIQ"><img alt="Repository" src="https://img.shields.io/badge/Repository-ResolveIQ-181717?logo=github" /></a>
  <img alt="Academic project" src="https://img.shields.io/badge/Context-MCA%20AI%20%26%20ML-blue" />
  <img alt="Backend" src="https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi" />
  <img alt="Frontend" src="https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-3178C6?logo=typescript" />
  <img alt="Execution model" src="https://img.shields.io/badge/AI%20execution-Local--first-4C8A63" />
</p>

> **Project theme:** Understand Issues. Resolve Faster. Work Smarter.  
> **Academic context:** MCA (Artificial Intelligence & Machine Learning) — MAI-306 Natural Language Processing Minor Project.

---

## Abstract

ResolveIQ AI is an academic prototype of an integrated IT service management (ITSM) and knowledge-management platform. It brings together employee complaint submission, automated ticket classification, priority recommendation, technical entity extraction, duplicate-incident discovery, service-level agreement (SLA) tracking, support workflows, operational reporting and a document-grounded knowledge assistant.

The system applies local Natural Language Processing (NLP) and machine-learning components to incoming support requests. Its classification pipeline uses TF-IDF representations with Linear Support Vector Machine (SVM), Logistic Regression and Multinomial Naive Bayes models. Priority recommendations combine model output with explicit business rules informed by ITIL-style incident priorities. A separate retrieval workflow searches locally stored troubleshooting documents and returns answers with document and page references.

ResolveIQ is designed to run without calling a hosted generative-AI API during normal application use. This local-first design makes the project suitable for studying privacy-conscious NLP workflows and explainable support automation in a resource-constrained academic environment. It is a prototype rather than a certified or production-validated enterprise ITSM product; its scale, model performance and operational readiness require further evaluation.

## Contents

- [Problem statement](#problem-statement)
- [Aim and objectives](#aim-and-objectives)
- [What makes ResolveIQ different](#what-makes-resolveiq-different)
- [Comparative positioning](#comparative-positioning)
- [Capabilities](#capabilities)
- [System architecture](#system-architecture)
- [AI and NLP workflow](#ai-and-nlp-workflow)
- [Knowledge assistant design](#knowledge-assistant-design)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Installation and execution](#installation-and-execution)
- [Demo accounts](#demo-accounts)
- [Database and machine-learning operations](#database-and-machine-learning-operations)
- [Testing](#testing)
- [Evaluation and current project position](#evaluation-and-current-project-position)
- [Limitations](#limitations)
- [Future work](#future-work)
- [Academic and technical documentation](#academic-and-technical-documentation)

---

## Problem statement

IT support teams routinely process requests that arrive as unstructured messages. A support agent may need to identify the affected service, determine the incident category and urgency, locate a suitable troubleshooting procedure, check for similar open tickets and monitor the applicable SLA. When these activities rely heavily on manual review or disconnected tools, response times and routing consistency can suffer.

Common challenges addressed by this project include:

1. **Manual ticket triage:** Requests must be interpreted and routed to an appropriate support category or team.
2. **Inconsistent priority assignment:** Technical impact and urgency can be confused with the emotional tone of a message.
3. **Duplicate incidents:** Several users may report the same underlying service disruption.
4. **Fragmented troubleshooting information:** Procedures may be spread across PDF, DOCX and text-based runbooks.
5. **Limited operational visibility:** Support teams need a consistent view of ticket status, SLA state and service activity.
6. **Data-boundary concerns:** Sending internal support requests to external AI services may be unsuitable for some learning scenarios or organizational environments.

ResolveIQ explores how local NLP, explicit workflow rules and document retrieval can support these activities in one application.

## Aim and objectives

The aim is to design and implement a full-stack prototype that applies NLP and machine learning to common IT service-desk workflows.

The project objectives are to:

- Provide separate Employee and Technical Support portals, alongside an Administrator console, with role-based access control (RBAC) and JWT-based authentication.
- Classify support requests into **8 top-level IT categories and 32 subcategories** using locally stored scikit-learn models.
- Recommend incident priorities from **P1 to P4** using model predictions and transparent business rules.
- Extract **7 classes of technical entities**, including devices, software, operating systems, error codes, network indicators, timestamps and departments.
- Identify potentially duplicate open tickets using TF-IDF and cosine similarity.
- Retrieve relevant content from local PDF, DOCX and TXT runbooks and provide document/page references with assistant responses.
- Track SLA states, including `ON_TRACK`, `AT_RISK`, `BREACHED` and `MET`.
- Provide PDF and Excel exports for operational reporting.
- Record chatbot feedback and adapt answer presentation preferences through a contextual, SQLite-persisted bandit mechanism.

## What makes ResolveIQ different

ResolveIQ's principal design distinction is its **integration of local NLP-based ticket triage, rule-based operational decisions and document-grounded assistance within a single service-desk workflow**.

### 1. Local-first AI execution

The application does not depend on OpenAI, Gemini, Claude, Groq or another hosted generative-AI API for its normal NLP classification and knowledge-assistance workflows. The classifier, retrieval pipeline, model artefacts, knowledge documents and application database are intended to run within the local deployment environment. Initial installation still requires the relevant runtime packages to be available, and deployment infrastructure may have its own network requirements.

### 2. Classification and priority are treated as separate decisions

A message's sentiment is not treated as a substitute for technical urgency. ResolveIQ first predicts a ticket category and then combines classification output with explicit priority rules to recommend a P1–P4 level. This separation makes the priority logic easier to inspect and adjust than a single opaque prediction.

### 3. Retrieval-grounded assistance instead of unsupported generation

The knowledge assistant retrieves passages from local runbooks and uses those passages to form an answer with document/page references. It does not claim to be a foundation language model and does not train a generative LLM. When the retrieved evidence is insufficient, the assistant is designed to request more information rather than invent a troubleshooting procedure.

### 4. Operational workflow around the models

The project goes beyond a stand-alone text classifier. Predictions are placed in the context of employee ticket submission, support queues, ticket investigation, duplicate matching, SLA tracking, administration and reporting.

### 5. Feedback adapts answer format, not the foundation model

The chatbot records user feedback and uses a contextual epsilon-greedy bandit to adjust the selection of response formats, such as stepwise guidance, quick checks or detailed answers. This is a lightweight adaptation mechanism; it should not be described as online retraining of a generative language model.

## Comparative positioning

The following table compares broad solution approaches at the level of design patterns. It is **not** a benchmark of named vendors or commercial products. Individual ITSM platforms vary significantly in their features, deployment models and AI capabilities.

| Dimension | Predominantly manual service desk | Hosted-LLM assistant pattern | ResolveIQ design |
|---|---|---|---|
| Initial ticket triage | Primarily agent interpretation | Often prompt- or model-driven | Local TF-IDF classifiers: Linear SVM, Logistic Regression and Naive Bayes |
| Priority recommendation | Agent judgement or configured rules | May be model-generated or rules-assisted | ML output combined with explicit P1–P4 business rules |
| Technical entities | Identified by the agent or separate tools | Depends on the selected model and prompt | Local extraction across 7 defined entity classes |
| Duplicate discovery | Manual comparison or platform-specific feature | Not inherent to a general-purpose assistant | TF-IDF cosine-similarity matching for open tickets |
| Knowledge assistance | Search and read runbooks manually | Can use retrieval with hosted generation | Local retrieval with extractive, source-grounded responses and page references |
| Runtime AI dependency | Depends on the tools in use | Commonly requires access to a hosted model API | No hosted generative-AI API required for the implemented local NLP workflows |
| Operational workflow | May span multiple tools or queues | Often an assistant layered over other systems | Employee, Support and Admin portals with ticket, SLA and reporting workflows |
| Adaptation from feedback | Depends on organizational process | Depends on the hosted service | Feedback-informed selection of answer presentation formats |

### Where ResolveIQ stands

ResolveIQ is best positioned as an **integrated academic proof of concept** demonstrating how local machine learning and retrieval can be incorporated into an IT support workflow. Its contribution is the combination of several practical components in one demonstrator, with an emphasis on local execution, inspectable priority rules and evidence-linked knowledge assistance.

It should not yet be positioned as a replacement for mature enterprise ITSM platforms. The project does not provide published, independently reproduced benchmarks against commercial systems, large-scale production evidence, formal security certification or validated performance across diverse enterprise ticket datasets. Its current value is as a working academic implementation and a foundation for further testing and research.

---

## Capabilities

### Employee portal

- Submit IT complaints using natural-language descriptions.
- View ticket information and status associated with the signed-in account.
- Review the NLP pre-submission preview and available category/priority controls.
- Ask the ResolveIQ chatbot for troubleshooting guidance based on the local knowledge base.

### Technical Support portal

- Work with assigned, unassigned and wider ticket queues.
- Review classification confidence, extracted technical entities and priority recommendations.
- Investigate tickets, add internal notes and progress the ticket workflow.
- Review likely duplicate tickets and choose whether to link, merge or ignore a match.
- Monitor SLA countdowns and ticket states.
- Export operational reports to PDF and Excel.

### Administrator portal

- Manage user accounts, roles and activation.
- Manage departments and ticket categories.
- Configure SLA policies.
- Review the AI Model Registry and available model evaluation information.
- Access security audit logs.

### Platform-level implementation snapshot

The following figures describe the implementation footprint stated in the project documentation. They are **counts of configured features and components, not model-accuracy or performance scores**.

```mermaid
xychart-beta
    title "ResolveIQ implementation footprint (component counts)"
    x-axis ["Categories", "Subcategories", "NER classes", "UI pages", "DB tables", "Acceptance tests"]
    y-axis "Count" 0 --> 35
    bar [8, 32, 7, 29, 20, 18]
```

| Measure | Documented scope |
|---|---:|
| Top-level ticket categories | 8 |
| Ticket subcategories | 32 |
| Technical entity classes | 7 |
| User-interface pages | 29 |
| SQLite tables | 20 (17 core + 3 chatbot-related) |
| Acceptance-test scenarios | 18 |

---

## System architecture

ResolveIQ uses a React/TypeScript client communicating with a FastAPI backend over a REST/JSON interface. The backend coordinates authentication, ticket workflows, the local NLP/ML engine, SLA calculations, knowledge retrieval, persistence and report generation.

```mermaid
flowchart TB
    subgraph CLIENT[Presentation layer - React 18 and TypeScript]
        PUBLIC[Public landing and authentication]
        EMP[Employee portal]
        SUP[Technical Support workspace]
        ADM[Administrator console]
    end

    API[FastAPI REST API\nJWT authentication and RBAC]

    subgraph SERVICES[Application services]
        TICKET[Ticket workflow and assignment]
        SLA[SLA calculation and state tracking]
        REPORT[PDF and Excel reporting]
        CHAT[Knowledge assistant service]
        AUDIT[Administration and audit services]
    end

    subgraph AI[Local NLP and machine-learning layer]
        PRE[Text preprocessing]
        TFIDF[TF-IDF feature extraction]
        CLASS[NB / Logistic Regression / Linear SVM]
        PRIORITY[Hybrid P1-P4 priority rules]
        NER[Technical entity extraction]
        DUP[Duplicate similarity matching]
        RETRIEVE[Local knowledge retrieval]
    end

    subgraph DATA[Local data and artefacts]
        DB[(SQLite database\n20 tables)]
        KB[(PDF / DOCX / TXT runbooks)]
        MODELS[(Serialized ML artefacts)]
        EXPORTS[(PDF and Excel exports)]
    end

    PUBLIC --> API
    EMP --> API
    SUP --> API
    ADM --> API
    API --> TICKET
    API --> SLA
    API --> REPORT
    API --> CHAT
    API --> AUDIT
    TICKET --> PRE
    PRE --> TFIDF
    TFIDF --> CLASS
    CLASS --> PRIORITY
    PRE --> NER
    TFIDF --> DUP
    CHAT --> RETRIEVE
    KB --> RETRIEVE
    MODELS --> CLASS
    CLASS --> TICKET
    PRIORITY --> TICKET
    NER --> TICKET
    DUP --> TICKET
    TICKET --> DB
    SLA --> DB
    CHAT --> DB
    AUDIT --> DB
    REPORT --> EXPORTS
```

### Architectural boundaries

- **Client:** Presents role-specific workflows and communicates with the backend through the API.
- **Application layer:** Enforces access rules and coordinates ticket, SLA, chatbot, administration and reporting operations.
- **AI layer:** Runs local text processing, classification, entity extraction, priority recommendation, similarity matching and knowledge retrieval.
- **Persistence layer:** Stores application records in SQLite by default and keeps local knowledge documents and serialized model artefacts available to the relevant services.

SQLite is the default database configuration. The project documentation describes the SQLAlchemy models as PostgreSQL-compatible through `DATABASE_URL`; a production PostgreSQL deployment should be configured and tested separately.

## AI and NLP workflow

### Ticket classification and priority recommendation

```mermaid
flowchart TD
    A[Employee submits a natural-language issue] --> B[Text preprocessing]
    B --> C[TF-IDF vector representation]
    C --> D1[Linear SVM]
    C --> D2[Logistic Regression]
    C --> D3[Multinomial Naive Bayes]
    D1 --> E[Category prediction and confidence information]
    D2 --> E
    D3 --> E
    E --> F[Hybrid priority decision]
    F --> G[Apply explicit P1-P4 business rules]
    B --> H[Technical entity extraction]
    E --> I[Potential duplicate-ticket search]
    G --> J[Ticket preview and support workflow]
    H --> J
    I --> J
```

The documented classification scope comprises 8 top-level categories and 32 subcategories. The implementation includes three scikit-learn model families: Multinomial Naive Bayes, Logistic Regression and Linear SVM. The priority layer combines machine-learning output with explicit business rules rather than treating message sentiment as the sole indicator of urgency.

### Duplicate-incident discovery

ResolveIQ represents ticket text using TF-IDF and compares it with open tickets using cosine similarity. The resulting matches are presented as potential duplicates for support-agent review. Similarity is a decision-support signal; it does not establish that two tickets describe the same incident without human review.

### Technical entity extraction

The project defines seven entity classes:

1. Devices
2. Software
3. Operating systems
4. Error codes
5. Network indicators
6. Timestamps
7. Departments

These extracted values provide additional context for investigation and ticket handling.

## Knowledge assistant design

The ResolveIQ chatbot follows a local retrieval-grounded workflow:

```mermaid
flowchart TD
    Q[User asks a troubleshooting question] --> N[Normalize and process query]
    N --> S[Search indexed local runbook chunks]
    S --> R[Retrieve relevant passages]
    R --> C{Is the retrieved evidence sufficient?}
    C -->|Yes| A[Compose a grounded response]
    A --> P[Attach document and page references]
    C -->|No| M[Ask the user for more information]
    P --> F[Collect optional helpful / not helpful feedback]
    F --> B[Update response-format preference statistics]
```

Supported source formats include PDF, DOCX and TXT. For PDF documents, page references depend on extractable digital text; image-only scanned pages require OCR preprocessing before their content can be indexed.

The chatbot can also support authenticated ticket-status queries for the currently signed-in employee and guidance on raising a ticket. Its feedback mechanism adjusts the preferred presentation style (for example, stepwise instructions, quick checks or a detailed explanation). It does not update the underlying foundation-model weights because no generative foundation model is part of the implemented chatbot workflow.

---

## Technology stack

| Layer | Technologies | Purpose |
|---|---|---|
| Frontend | React 18, TypeScript, Vite 5, Tailwind CSS | Client application and responsive role-based interfaces |
| UI and visualization | Framer Motion, Recharts, Lucide React | Motion, charts and interface icons |
| Routing and forms | React Router v6, React Hook Form, Zod | Navigation, form handling and validation |
| Backend | Python 3.10+, FastAPI, Pydantic v2 | REST API and request/response validation |
| ORM and database | SQLAlchemy 2.0, SQLite | Relational persistence and database access |
| Authentication | PBKDF2-HMAC-SHA256 password hashing, HS256 JWT | Password hashing and token-based authentication |
| NLP and ML | scikit-learn, NumPy, SciPy | TF-IDF features and classification models |
| Document processing | pypdf, python-docx | PDF and DOCX text extraction |
| Reporting | ReportLab, openpyxl | PDF and Excel report generation |
| Testing | `unittest`, `pytest` | Automated test coverage |

---

## Project structure

```text
ResolveIQ/
├── backend/
│   ├── app/
│   │   ├── ai_engine/          # Local NLP and ML pipeline
│   │   ├── api/                # API package
│   │   ├── core/               # Configuration, security and rate limiting
│   │   ├── database/           # Database session and schema
│   │   ├── models/             # Data models
│   │   ├── reporting/          # Report generation
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # Ticket, chatbot, KB and SLA services
│   │   └── main.py             # FastAPI application entry point
│   ├── tests/                  # Backend tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable UI components
│   │   ├── context/            # Authentication and theme contexts
│   │   ├── layouts/            # Application layouts
│   │   ├── pages/              # Public, employee, support and admin pages
│   │   ├── services/           # API client services
│   │   ├── types/              # TypeScript types
│   │   └── utils/              # Client utilities
│   ├── package.json
│   └── vite.config.ts
├── ml/
│   ├── artifacts/              # Serialized models and evaluation metrics
│   ├── datasets/               # Local ticket training data
│   └── training/               # Model training scripts
├── knowledge_base/
│   └── documents/              # Local PDF, DOCX and TXT runbooks
├── storage/                    # Runtime uploads and generated reports
├── docs/                       # Architecture, SRS, API and user documentation
├── scripts/                    # Windows setup, start, stop and database scripts
├── .env.example                # Environment-variable template
├── .gitignore
└── README.md
```

> Runtime folders and generated files may be created during setup. The exact contents of `storage/` and local database files depend on the environment in which the application is run.

## Requirements

- Windows 10/11, macOS or Linux. The provided convenience scripts target Windows.
- Python 3.10, 3.11 or 3.12, with `pip` and `venv`.
- Node.js 18 or later and npm.
- Visual Studio Code or another suitable code editor (recommended, not required).

The local NLP workflow is designed for a standard development machine and does not require a dedicated GPU. Resource use will depend on the dataset, document collection and environment.

## Installation and execution

### Windows: automated setup

1. Clone the repository and open a terminal in the project root.
2. Run the setup script:

   ```bat
   scripts\setup.bat
   ```

The setup script is intended to verify Python and Node.js, create the backend virtual environment, install dependencies, train the local NLP models, index the bundled knowledge-base documents and seed the local SQLite database.

3. Start the application:

   ```bat
   scripts\start.bat
   ```

4. Open the frontend at `http://127.0.0.1:5173`.
5. Open the FastAPI Swagger interface at `http://127.0.0.1:8000/docs`.
6. To stop the services, run:

   ```bat
   scripts\stop.bat
   ```

### Manual launch

If dependencies and local artefacts have already been prepared, the backend and frontend can be started separately.

**Terminal 1 — backend (PowerShell):**

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — frontend:**

```powershell
cd frontend
npm run dev
```

The development addresses are:

| Component | Address |
|---|---|
| Frontend | `http://127.0.0.1:5173` |
| Backend API | `http://127.0.0.1:8000` |
| Swagger / OpenAPI documentation | `http://127.0.0.1:8000/docs` |

For environment-specific configuration, review `.env.example` and the backend configuration module before starting the application. Do not commit real `.env` files, credentials, API keys or private operational data.

## Demo accounts

The project documentation lists the following seeded accounts for **local development and demonstration only**.

| Portal | Role | Email | Password |
|---|---|---|---|
| Employee | Employee | `employee@resolveiq.local` | `Employee@123` |
| Employee | Employee | `priya.sharma@resolveiq.local` | `Employee@123` |
| Technical Support | Support Agent | `support@resolveiq.local` | `Support@123` |
| Technical Support | Support Agent (NetSec) | `rohan.verma@resolveiq.local` | `Support@123` |
| Technical Support | Technical Team Lead | `lead@resolveiq.local` | `Lead@12345` |
| Technical Support | Administrator | `admin@resolveiq.local` | `Admin@12345` |

**Security notice:** These are sample credentials, not production credentials. Change or remove them before any deployment beyond a controlled local demonstration. Configure a strong secret for JWT signing and review all default accounts and settings before exposing the application to a network.

## Database and machine-learning operations

### Re-seed the local database

The seed script can be used to reset and populate the demonstration database and its sample records:

```powershell
python scripts/seed_database.py
```

The project documentation describes the seed data as including 18 demo accounts, 6 knowledge-base runbooks and 55 sample tickets. Running a seeder may overwrite existing local demo data; back up any records you need before using it.

### Retrain the NLP models

To retrain the documented classification models:

```powershell
python ml/training/train_models.py
```

The serialized model files are stored in `ml/artifacts/`. The repository also includes `ml/artifacts/evaluation_metrics.json`; consult that file for the evaluation values produced by the project's current training run. Do not infer model quality from the number of categories or training samples alone.

---

## Testing

The documented acceptance suite contains 18 scenarios. Run it from the repository root:

```powershell
python -m unittest backend/tests/test_acceptance.py -v
```

Run the chatbot regression tests separately:

```powershell
python -m unittest backend/tests/test_chatbot.py -v
```

A successful test run indicates that the tested scenarios passed in that environment. It does not, by itself, establish production readiness, security certification or generalization to unseen enterprise datasets.

## Evaluation and current project position

ResolveIQ combines an end-to-end support workflow with three local classification model families, a hybrid priority layer, technical entity extraction, duplicate matching and a retrieval-grounded knowledge assistant. This makes it a useful academic demonstrator for exploring how multiple NLP techniques can contribute to a practical IT support process.

The project documentation identifies a training corpus of approximately **480 samples**. That dataset size is appropriate to describe as a project-level experimental corpus; it is not evidence that the models will generalize to the volume, language variation or class imbalance found in a large enterprise environment.

A rigorous evaluation should report, at minimum:

- Per-class precision, recall and F1-score, alongside macro and weighted averages.
- A confusion matrix for the ticket-category classifier.
- Priority recommendation results evaluated separately from category classification.
- Duplicate-detection precision and recall at documented similarity thresholds.
- Retrieval relevance and citation correctness for the knowledge assistant.
- Runtime, memory use and response latency on a specified machine.
- Performance on a held-out dataset that was not used for training or model selection.

The repository contains an evaluation-metrics JSON file, but this README does not claim a particular accuracy figure or superiority over another product. Report only metrics that can be reproduced from the current artefacts and test data.

## Limitations

1. **Retrieval-grounded rather than generative:** The chatbot retrieves and composes answers from local document passages. It is not a general-purpose conversational foundation model and does not generate new technical knowledge independently.
2. **PDF extraction constraints:** `pypdf` extracts embedded digital text. Image-only scanned PDFs need OCR preprocessing before indexing.
3. **Dataset scale:** The documented training corpus is limited in size. Broader and independently labelled datasets are needed to establish robust performance across organizations and ticket types.
4. **Evaluation scope:** The documented acceptance tests and local evaluation artefacts are useful for project validation but do not replace external testing, security review or operational load testing.
5. **Deployment hardening:** Before production use, the system would need a formal threat model, secret management, secure deployment configuration, backup and recovery procedures, monitoring, audit review and load testing.
6. **Database deployment:** SQLite is the default. A PostgreSQL deployment requires environment configuration and deployment-specific testing.

## Future work

Potential extensions include:

- An optional local generative model adapter, such as Ollama with a suitably selected small language model, while preserving a retrieval-grounding and evidence-display policy.
- WebSocket-based live presence and collaborative ticket updates for multiple support agents.
- Email or webhook ingestion for incoming service alerts and ticket creation.
- Larger, more diverse and carefully labelled ticket datasets, with repeatable train/validation/test splits.
- Comparative experiments across classification models, retrieval strategies and duplicate-detection thresholds.
- Expanded accessibility, security, observability, deployment automation and database migration support.

## Academic and technical documentation

Further project details are organized in the `docs/` directory:

- `docs/SRS.md` — Software Requirements Specification.
- `docs/ARCHITECTURE.md` — System architecture.
- `docs/DATABASE_DESIGN.md` — Database design.
- `docs/API_DOCUMENTATION.md` — API documentation.
- `docs/AI_MODEL_DOCUMENTATION.md` — AI and model documentation.
- `docs/CHATBOT_IMPLEMENTATION.md` — Knowledge assistant implementation.
- `docs/USER_GUIDE.md` — User guide.
- `docs/REDESIGN_AND_THEME.md` — Interface and visual design notes.

---

## Academic integrity and project scope

ResolveIQ AI is presented as an academic software-engineering and applied-NLP project. Descriptions of features in this README refer to the implementation and project documentation; they should not be interpreted as independent certification, production endorsement or a comparative product benchmark. Any evaluation claims in an academic report should cite the actual experiment setup, dataset split, metric definitions and reproducible results.

<p align="center">
  <strong>ResolveIQ AI</strong><br />
  <em>Understand Issues. Resolve Faster. Work Smarter.</em>
</p>
