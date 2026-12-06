"""
ResolveIQ AI - 18-Scenario Automated Quality Assurance & Acceptance Test Suite.
Validates all core enterprise acceptance criteria specified in Section 17:
- TEST 1:  Employee registration & login
- TEST 2:  Employee complaint submission
- TEST 3:  Database persistence & relational integrity
- TEST 4:  Local NLP engine complaint analysis
- TEST 5:  AI category & priority recommendations
- TEST 6:  Technical agent separate login & role gate
- TEST 7:  Agent views queue and accepts ticket
- TEST 8:  Agent updates status and records investigation notes
- TEST 9:  Employee visibility of ticket updates
- TEST 10: Duplicate ticket detection
- TEST 11: Knowledge assistant local retrieval (RAG)
- TEST 12: Knowledge assistant displays grounded citations & refusals
- TEST 13: SLA deadline backend calculations
- TEST 14: PDF & Excel report exports
- TEST 15: RBAC protection on administrative/support endpoints
- TEST 16: Metadata & options endpoint payload validation
- TEST 17: Zero external AI API dependency verification
- TEST 18: Complete end-to-end employee-to-agent lifecycle workflow
"""
import json
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.core.config import settings
from app.core.security import decode_access_token
from app.database.session import fetch_all, fetch_one, get_db_connection
from app.main import LocalTestClient


class TestResolveIQAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = LocalTestClient()

    def test_01_employee_registration_and_login(self):
        """TEST 1: An employee can register and log in."""
        reg_payload = {
            "full_name": "Test Employee Acceptance",
            "email": "test.employee.accept@resolveiq.local",
            "password": "Password@123",
            "department_id": 1,
        }
        res_reg = self.client.post("/api/v1/auth/register", json=reg_payload)
        self.assertIn(res_reg.status_code, [201, 409], f"Reg failed: {res_reg.json()}")

        login_payload = {
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }
        res_login = self.client.post("/api/v1/auth/login", json=login_payload)
        self.assertEqual(res_login.status_code, 200)
        data = res_login.json()
        self.assertIn("access_token", data)
        self.assertEqual(data["user"]["role"], "Employee")
        self.assertEqual(data["user"]["portal_type"], "employee")

    def test_02_employee_submit_complaint(self):
        """TEST 2: An employee can submit an IT complaint."""
        login_res = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()
        token = login_res["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        complaint = {
            "subject": "Cisco AnyConnect VPN throws Error 412 when connecting remotely",
            "description": "Unable to establish corporate VPN tunnel from my home Wi-Fi. Cisco AnyConnect throws Error 412: The remote peer is no longer responding on gateway vpn-indore.resolveiq.local. Happening since morning at 09:00 AM.",
            "impact": "Individual",
            "urgency": "High",
            "affected_device": "Dell Latitude 7440",
            "location": "Remote / Home Office",
        }
        res = self.client.post("/api/v1/tickets", json=complaint, headers=headers)
        self.assertEqual(res.status_code, 201)
        ticket = res.json()
        self.assertTrue(ticket["ticket_number"].startswith("RIQ-2026-"))
        self.assertEqual(ticket["status"], "OPEN")
        self.assertEqual(ticket["ai_category"], "Network")

    def test_03_complaint_stored_in_database(self):
        """TEST 3: The complaint is stored in the database with relational integrity."""
        with get_db_connection() as conn:
            ticket = fetch_one(conn, "SELECT * FROM tickets ORDER BY id DESC LIMIT 1")
            self.assertIsNotNone(ticket)
            events = fetch_all(conn, "SELECT * FROM ticket_events WHERE ticket_id = ?", (ticket["id"],))
            self.assertGreaterEqual(len(events), 1)
            pred = fetch_one(conn, "SELECT * FROM ai_predictions WHERE ticket_id = ?", (ticket["id"],))
            self.assertIsNotNone(pred)

    def test_04_nlp_engine_analyses_complaint(self):
        """TEST 4: The NLP engine analyses the complaint locally."""
        login_res = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()
        token = login_res["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        payload = {
            "subject": "PostgreSQL database connection pool exhausted FATAL 502 Bad Gateway",
            "description": "db-prod-01 connection pool exhausted on port 5432. All pods in namespace prod-core crashing with OOMKilled exit code 137.",
            "impact": "Organization-Wide",
            "urgency": "Critical",
        }
        res = self.client.post("/api/v1/tickets/analyze-preview", json=payload, headers=headers)
        self.assertEqual(res.status_code, 200)
        analysis = res.json()
        self.assertIn("classification", analysis)
        self.assertIn("priority", analysis)
        self.assertIn("sentiment", analysis)
        self.assertIn("entities", analysis)
        self.assertIn("summary", analysis)

    def test_05_ticket_receives_ai_category_and_priority(self):
        """TEST 5: The ticket receives an AI category and priority recommendation."""
        login_res = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()
        token = login_res["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        complaint = {
            "subject": "Dell workstation BSOD CRITICAL_PROCESS_DIED 0x000000EF",
            "description": "Dell Latitude 7440 crashes with blue screen 0x000000EF CRITICAL_PROCESS_DIED and NVMe SMART diagnostic code 2000-0142.",
            "impact": "Individual",
            "urgency": "High",
        }
        ticket = self.client.post("/api/v1/tickets", json=complaint, headers=headers).json()
        self.assertEqual(ticket["ai_category"], "Hardware")
        self.assertIn(ticket["priority"], ["P1", "P2", "P3"])
        self.assertGreater(ticket["ai_confidence"], 0.70)

    def test_06_technical_agent_separate_login(self):
        """TEST 6: A technical agent can log in separately & role validation is enforced."""
        # Employee attempting technical login must be rejected
        emp_bad_login = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "technical",
        })
        self.assertEqual(emp_bad_login.status_code, 403)

        # Technical agent login succeeds
        agent_login = self.client.post("/api/v1/auth/login", json={
            "email": "support@resolveiq.local",
            "password": "Support@123",
            "portal_type": "technical",
        })
        self.assertEqual(agent_login.status_code, 200)
        data = agent_login.json()
        self.assertEqual(data["user"]["role"], "Support Agent")
        self.assertEqual(data["user"]["portal_type"], "technical")

    def test_07_agent_view_and_accept_ticket(self):
        """TEST 7: The agent can view and accept the ticket."""
        agent_token = self.client.post("/api/v1/auth/login", json={
            "email": "support@resolveiq.local",
            "password": "Support@123",
            "portal_type": "technical",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {agent_token}"}

        unassigned = self.client.get("/api/v1/tickets?assigned=unassigned", headers=headers).json()
        self.assertGreater(unassigned["total"], 0)
        target_ticket = unassigned["items"][0]
        tid = target_ticket["id"]

        update_res = self.client.patch(
            f"/api/v1/tickets/{tid}",
            json={"assigned_agent_id": 3, "status": "ASSIGNED"},
            headers=headers,
        )
        self.assertEqual(update_res.status_code, 200)
        updated = update_res.json()
        self.assertEqual(updated["status"], "ASSIGNED")
        self.assertEqual(updated["assigned_agent_id"], 3)

    def test_08_agent_update_status_and_investigation_notes(self):
        """TEST 8: The agent can update status and add investigation notes."""
        agent_token = self.client.post("/api/v1/auth/login", json={
            "email": "support@resolveiq.local",
            "password": "Support@123",
            "portal_type": "technical",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {agent_token}"}

        with get_db_connection() as conn:
            tid = fetch_one(conn, "SELECT id FROM tickets WHERE status = 'ASSIGNED' LIMIT 1")["id"]

        comment_res = self.client.post(
            f"/api/v1/tickets/{tid}/comments",
            json={"body": "Internal investigation note: Checked firewall logs on port 4500.", "is_internal": True},
            headers=headers,
        )
        self.assertEqual(comment_res.status_code, 201)

        patch_res = self.client.patch(
            f"/api/v1/tickets/{tid}",
            json={"status": "IN_PROGRESS", "priority": "P2", "priority_reason": "Impacts remote engineer availability"},
            headers=headers,
        )
        self.assertEqual(patch_res.status_code, 200)
        ticket = patch_res.json()
        self.assertEqual(ticket["status"], "IN_PROGRESS")
        self.assertEqual(ticket["priority"], "P2")

    def test_09_employee_visibility_of_updates(self):
        """TEST 9: The employee can see updates, but internal notes are hidden."""
        with get_db_connection() as conn:
            ticket_row = fetch_one(conn, "SELECT id, requester_id FROM tickets WHERE status = 'IN_PROGRESS' LIMIT 1")
            tid = ticket_row["id"]
            req_email = fetch_one(conn, "SELECT email FROM users WHERE id = ?", (ticket_row["requester_id"],))["email"]

        emp_token = self.client.post("/api/v1/auth/login", json={
            "email": req_email,
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {emp_token}"}

        res = self.client.get(f"/api/v1/tickets/{tid}", headers=headers)
        self.assertEqual(res.status_code, 200)
        detail = res.json()
        self.assertEqual(detail["status"], "IN_PROGRESS")
        for comment in detail.get("comments", []):
            self.assertEqual(comment["is_internal"], 0, "Internal note must not leak to Employee!")

    def test_10_similar_tickets_detected(self):
        """TEST 10: Similar tickets can be detected via duplicate detection."""
        with get_db_connection() as conn:
            dup_row = fetch_one(conn, "SELECT * FROM duplicate_matches LIMIT 1")
            self.assertIsNotNone(dup_row)
            self.assertGreaterEqual(dup_row["similarity_score"], 0.30)

    def test_11_knowledge_assistant_retrieval(self):
        """TEST 11: The knowledge assistant retrieves relevant local documentation."""
        emp_token = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {emp_token}"}

        query = {"question": "How do I fix connected to Wi-Fi but no internet access or DNS error?"}
        res = self.client.post("/api/v1/knowledge/ask", json=query, headers=headers)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data["grounded"])
        self.assertGreater(data["confidence"], 0.50)
        self.assertIn("ipconfig /flushdns", data["answer"])

    def test_12_knowledge_assistant_citations_and_refusal(self):
        """TEST 12: The assistant displays real document references and refuses ungrounded questions."""
        emp_token = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {emp_token}"}

        # 1. Valid grounded query must have citations
        res = self.client.post("/api/v1/knowledge/ask", json={"question": "Cisco AnyConnect VPN error 412 peer not responding"}, headers=headers)
        self.assertEqual(res.status_code, 200)
        citations = res.json().get("citations", [])
        self.assertGreater(len(citations), 0)
        self.assertEqual(citations[0]["doc_code"], "KB-001")
        self.assertEqual(citations[0]["page_number"], 1)

        # 2. Irrelevant query must be refused cleanly without hallucinated citations
        irrelevant = self.client.post("/api/v1/knowledge/ask", json={"question": "What is the recipe for chocolate chip cookies?"}, headers=headers)
        self.assertEqual(irrelevant.status_code, 200)
        data = irrelevant.json()
        self.assertFalse(data["grounded"])
        self.assertEqual(len(data["citations"]), 0)

    def test_13_sla_deadlines_calculated_correctly(self):
        """TEST 13: SLA deadlines are calculated correctly on the backend."""
        with get_db_connection() as conn:
            ticket = fetch_one(conn, "SELECT priority, response_due_at, resolution_due_at, created_at FROM tickets WHERE priority = 'P1' LIMIT 1")
            self.assertIsNotNone(ticket)
            self.assertTrue(len(ticket["response_due_at"]) >= 19)
            self.assertTrue(len(ticket["resolution_due_at"]) >= 19)

    def test_14_pdf_and_excel_reports_exported(self):
        """TEST 14: The manager can generate PDF and Excel reports."""
        lead_token = self.client.post("/api/v1/auth/login", json={
            "email": "lead@resolveiq.local",
            "password": "Lead@12345",
            "portal_type": "technical",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {lead_token}"}

        # PDF Report
        res_pdf = self.client.get("/api/v1/analytics/reports/ticket_management?format=pdf", headers=headers)
        self.assertEqual(res_pdf.status_code, 200)
        self.assertEqual(res_pdf.headers["Content-Type"], "application/pdf")
        self.assertTrue(len(res_pdf.content) > 1000)

        # Excel Report
        res_xlsx = self.client.get("/api/v1/analytics/reports/ticket_management?format=xlsx", headers=headers)
        self.assertEqual(res_xlsx.status_code, 200)
        self.assertIn("spreadsheetml", res_xlsx.headers["Content-Type"])
        self.assertTrue(len(res_xlsx.content) > 1000)

    def test_15_unauthorized_users_blocked_from_protected_records(self):
        """TEST 15: Unauthorized users cannot access protected pages or records."""
        emp_token = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()["access_token"]
        headers = {"Authorization": f"Bearer {emp_token}"}

        # Employee cannot view admin overview
        res_admin = self.client.get("/api/v1/admin/overview", headers=headers)
        self.assertEqual(res_admin.status_code, 403)

        # Employee cannot view analytics dashboard
        res_analytics = self.client.get("/api/v1/analytics/dashboard", headers=headers)
        self.assertEqual(res_analytics.status_code, 403)

    def test_16_metadata_options_endpoint(self):
        """TEST 16: Metadata options endpoint delivers complete categories, depts, agents, and SLAs."""
        res = self.client.get("/api/v1/meta/options")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["categories"]), 8)
        self.assertEqual(len(data["departments"]), 6)
        self.assertGreaterEqual(len(data["agents"]), 4)
        self.assertEqual(len(data["sla_policies"]), 4)

    def test_17_zero_external_api_dependency(self):
        """TEST 17: The application starts and functions without any external AI service."""
        health = self.client.get("/api/v1/health")
        self.assertEqual(health.status_code, 200)
        data = health.json()
        self.assertEqual(data["external_apis_used"], False)
        self.assertEqual(data["service"], settings.PROJECT_NAME)

    def test_18_end_to_end_lifecycle_workflow(self):
        """TEST 18: Full lifecycle: Open -> Assigned -> In Progress -> Resolved -> Feedback Closed."""
        # 1. Employee creates ticket
        emp_token = self.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        }).json()["access_token"]
        emp_hdrs = {"Authorization": f"Bearer {emp_token}"}

        new_t = self.client.post("/api/v1/tickets", json={
            "subject": "End-to-End Test: HP LaserJet printer paper jam 13.B9.D2",
            "description": "Printer on 3rd floor jammed with error 13.B9.D2. Print jobs backed up.",
            "impact": "Department",
            "urgency": "Medium",
        }, headers=emp_hdrs).json()
        tid = new_t["id"]
        self.assertEqual(new_t["status"], "OPEN")

        # 2. Agent accepts & resolves ticket
        agent_token = self.client.post("/api/v1/auth/login", json={
            "email": "support@resolveiq.local",
            "password": "Support@123",
            "portal_type": "technical",
        }).json()["access_token"]
        agent_hdrs = {"Authorization": f"Bearer {agent_token}"}

        self.client.patch(f"/api/v1/tickets/{tid}", json={"status": "IN_PROGRESS", "assigned_agent_id": 3}, headers=agent_hdrs)
        resolved_t = self.client.patch(
            f"/api/v1/tickets/{tid}",
            json={"status": "RESOLVED", "resolution_notes": "Cleared paper jam in fuser assembly and reset print queue."},
            headers=agent_hdrs,
        ).json()
        self.assertEqual(resolved_t["status"], "RESOLVED")

        # 3. Employee provides 5-star feedback, closing ticket
        closed_t = self.client.post(
            f"/api/v1/tickets/{tid}/feedback",
            json={"rating": 5, "comment": "Excellent prompt resolution by Aarav Mehta!"},
            headers=emp_hdrs,
        ).json()
        self.assertEqual(closed_t["status"], "CLOSED")
        self.assertEqual(closed_t["feedback_rating"], 5)


if __name__ == "__main__":
    unittest.main()
