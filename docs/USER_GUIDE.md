# End-User & Administrator Manual — ResolveIQ AI

## 1. Employee Portal Walkthrough
1. Navigate to `http://127.0.0.1:5173` and click **Employee Portal** (`employee@resolveiq.local` / `Employee@123`).
2. **Employee Dashboard:** View your open, in-progress, and resolved ticket counters.
3. **Raise Complaint:** Enter your issue subject and description. Click **Preview Local AI Triage** (or tab out of the description box) to see the predicted category, priority, and extracted technical entities. You may override the category or priority before clicking **Confirm & Submit Ticket**.
4. **AI Knowledge Assistant:** Type any troubleshooting question (e.g., *"How do I fix connected to Wi-Fi but no internet access?"*) to receive step-by-step guidance cited from local runbooks (`KB-001`..`KB-006`).
5. **Resolution Feedback:** Once an agent marks your ticket `RESOLVED`, open the ticket details page and submit a 1–5 star rating to close the ticket.

## 2. Technical Support Portal Walkthrough
1. Navigate to `/login-selection` and select **Technical Support Portal** (`support@resolveiq.local` / `Support@123` or `lead@resolveiq.local` / `Lead@12345`).
2. **Unassigned Queue:** Click **Claim Ticket** on any incoming complaint to assign it to yourself.
3. **Ticket Investigation:** Review the employee complaint alongside the **Local NLP Diagnostics** card, **Potentially Similar Open Complaints** (with *Link* and *Merge* buttons), and **Backend SLA Deadlines**.
4. **Internal Notes vs. Replies:** Check *"Mark as Internal Support Note"* to record private investigation findings hidden from employees, or leave it unchecked to reply to the employee.
5. **Analytics & Reports:** Export live PDF and Excel reports across all 6 operational report categories.

## 3. Administrator Console Walkthrough
1. Log in via the Technical Support Portal using `admin@resolveiq.local` / `Admin@12345`.
2. Manage active/inactive users, inspect RBAC permission scopes, adjust P1–P4 SLA response/resolution minutes, inspect the AI Model Registry, and review the immutable Security Audit Logs.
