import unittest
from fastapi.testclient import TestClient
from src.adapters.api.fastapi_app import app
from src.infrastructure.database import init_db

class TestAPIEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.client = TestClient(app)

    def test_health_check_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "healthy")
        self.assertEqual(data["service"], "Call-Centre Radar")

    def test_customers_listing(self):
        response = self.client.get("/api/customers")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_attention_queue(self):
        response = self.client.get("/api/attention-queue")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_wellness_board(self):
        response = self.client.get("/api/agent-wellness-board")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_trending_issues(self):
        response = self.client.get("/api/trending-issues")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_submit_feedback(self):
        payload = {
            "call_id": "demo_call",
            "field": "transcription",
            "old_value": "dispute free",
            "new_value": "dispute fee",
            "corrected_by": "lead_qa"
        }
        response = self.client.post("/api/feedback", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")

    def test_system_accuracy_stats(self):
        response = self.client.get("/api/system/accuracy")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("system_accuracy_percent", data)

if __name__ == '__main__':
    unittest.main()
