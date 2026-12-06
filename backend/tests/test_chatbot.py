"""Focused regression tests for the offline ResolveIQ conversational assistant."""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.main import LocalTestClient


class TestOfflineChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = LocalTestClient()
        employee = cls.client.post("/api/v1/auth/login", json={
            "email": "employee@resolveiq.local",
            "password": "Employee@123",
            "portal_type": "employee",
        })
        if employee.status_code != 200:
            raise RuntimeError(f"Cannot authenticate demo employee: {employee.json()}")
        cls.employee_headers = {"Authorization": f"Bearer {employee.json()['access_token']}"}

        support = cls.client.post("/api/v1/auth/login", json={
            "email": "support@resolveiq.local",
            "password": "Support@123",
            "portal_type": "technical",
        })
        if support.status_code != 200:
            raise RuntimeError(f"Cannot authenticate demo support user: {support.json()}")
        cls.support_headers = {"Authorization": f"Bearer {support.json()['access_token']}"}

    def test_local_runbook_answer_and_citations(self):
        response = self.client.post("/api/v1/chatbot/message", json={
            "message": "How do I troubleshoot Wi-Fi DNS and internet connectivity?"
        }, headers=self.employee_headers)
        self.assertEqual(response.status_code, 200, response.json())
        payload = response.json()
        self.assertTrue(payload["grounded"])
        self.assertGreaterEqual(len(payload["citations"]), 1)
        self.assertTrue(payload["conversation_id"])
        self.assertTrue(payload["message_id"])

        history = self.client.get(
            f"/api/v1/chatbot/conversations/{payload['conversation_id']}",
            headers=self.employee_headers,
        )
        self.assertEqual(history.status_code, 200)
        self.assertEqual(len(history.json()["messages"]), 2)

    def test_feedback_is_persisted_and_cannot_be_repeated(self):
        response = self.client.post("/api/v1/chatbot/message", json={
            "message": "How can I check a Windows laptop network connection?"
        }, headers=self.employee_headers)
        self.assertEqual(response.status_code, 200)
        message_id = response.json()["message_id"]
        feedback = self.client.post("/api/v1/chatbot/feedback", json={
            "message_id": message_id,
            "rating": "up",
        }, headers=self.employee_headers)
        self.assertEqual(feedback.status_code, 200)
        repeated = self.client.post("/api/v1/chatbot/feedback", json={
            "message_id": message_id,
            "rating": "down",
        }, headers=self.employee_headers)
        self.assertEqual(repeated.status_code, 400)

    def test_conversation_is_private_to_its_owner(self):
        response = self.client.post("/api/v1/chatbot/message", json={
            "message": "hello"
        }, headers=self.employee_headers)
        self.assertEqual(response.status_code, 200)
        conversation_id = response.json()["conversation_id"]
        denied = self.client.get(
            f"/api/v1/chatbot/conversations/{conversation_id}",
            headers=self.support_headers,
        )
        self.assertEqual(denied.status_code, 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
