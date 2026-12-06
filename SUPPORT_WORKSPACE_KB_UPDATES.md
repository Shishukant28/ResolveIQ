# Support Workspace & Knowledge Base updates

## Support Workspace
- Added four live visual breakdowns directly below the Incoming Total, Unassigned, P1 Critical and SLA Compliance KPI cards.
- Visuals use the dashboard analytics API: ticket status, active assignment coverage, priority mix and SLA state distribution.
- Added the full form **SLA — Service Level Agreement** and a plain-language explanation of On Track, Met, At Risk and Breached.
- Added `assigned_tickets` to the dashboard KPI payload so the assignment visual does not incorrectly count resolved tickets as currently assigned.

## Knowledge Base & Runbooks
- Added an idempotent startup seeder. On backend startup, missing built-in runbooks are indexed into the existing SQLite knowledge base; existing records are not overwritten.
- Added nine beginner-to-advanced runbooks: ticket lifecycle, Windows workstation, networking, identity/MFA, email/collaboration, endpoint security, Linux operations, cloud/container operations, and major incident management/RCA.
- Added a learning path, level badges, search and level filters to the Knowledge Base page.

## Apply
Extract this project folder over your existing project, keeping a backup first. Preserve your existing `backend/resolveiq.db` if it contains your real tickets. Start the backend normally; startup adds only missing KB-101 through KB-109 documents. Restart the Vite frontend to load the updated pages.

## Validation
- Python backend syntax compilation passed.
- Backend unit tests: 18 passed.
- Runbook seeding verified: 9 added on first run, 0 added on second run (idempotent).
- Frontend production build was not run in this environment because frontend dependencies (`node_modules`) were not installed.
