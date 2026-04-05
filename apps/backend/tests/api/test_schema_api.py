from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APIClient


class SchemaApiTests(SimpleTestCase):
    def setUp(self) -> None:
        self.client = APIClient()

    def test_openapi_schema_endpoint_returns_json(self) -> None:
        response = self.client.get(reverse("api-schema"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["openapi"], "3.0.3")
        self.assertIn("/api/v1/lessons/start/", response.data["paths"])
        self.assertIn("/api/v1/interactions/", response.data["paths"])

    def test_swagger_ui_endpoint_is_available(self) -> None:
        response = self.client.get(reverse("api-docs"))

        self.assertEqual(response.status_code, 200)
