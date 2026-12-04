from unittest.mock import patch

from django.db import DatabaseError
from django.test import SimpleTestCase
from django.urls import reverse


class HealthCheckTests(SimpleTestCase):
    def setUp(self):
        self.health_url = reverse("health-check")

    @patch("common.views.connection.ensure_connection")
    def test_health_check_returns_200_when_database_is_available(
        self, mock_ensure_connection
    ):
        response = self.client.get(self.health_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")
        self.assertEqual(response.json()["database"], "available")

    @patch("common.views.connection.ensure_connection")
    def test_health_check_returns_503_when_database_is_unavailable(
        self, mock_ensure_connection
    ):
        mock_ensure_connection.side_effect = DatabaseError(
            "Database connection failed"
        )

        response = self.client.get(self.health_url)

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["status"], "unhealthy")
        self.assertEqual(response.json()["database"], "unavailable")

    def test_health_check_only_accepts_get_requests(self):
        response = self.client.post(self.health_url)

        self.assertEqual(response.status_code, 405)