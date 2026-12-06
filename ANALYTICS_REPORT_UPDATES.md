# ResolveIQ AI — Analytics & Export Updates

## What's included
- Analytics page now shows live KPI cards and charts for category, status, priority, department and SLA breakdown.
- Every PDF and Excel report includes a visual overview with total/resolved/active counts, resolution rate, escalations and SLA breaches.
- PDF exports include status/category/priority/department charts and the selected report's detailed data table.
- Excel exports include an Overview sheet with five editable charts, a Report Data sheet, and a complete Complaint Register sheet.
- The Complaint Register includes ticket number, subject, full complaint description, category/subcategory, department, requester and email, assigned agent, affected device, location, impact, urgency, priority, status, SLA, AI classification/confidence/sentiment/summary, due dates, response/resolution timestamps, resolution notes, escalation flag, and created/updated timestamps.
- Category and department filters are applied to the report data and complaint register.
- The existing Triage/View missing Clock import fix is retained.

## Run
Backend (from `ResolveIQ-AI/backend`):
```powershell
..\venv\Scripts\activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Frontend (from `ResolveIQ-AI/frontend`):
```powershell
npm install
npm run dev
```

Open `http://127.0.0.1:5173`, sign in with a technical/support account, then open Analytics & Operational Reports.
