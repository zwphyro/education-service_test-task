from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient


@override_settings(CORS_ALLOW_ALL_ORIGINS=True)
class CORSTests(SimpleTestCase):
    def setUp(self) -> None:
        self.client = APIClient()

    def test_preflight_request_returns_cors_headers(self) -> None:
        response = self.client.options(
            reverse("api-schema"),
            HTTP_ORIGIN="http://localhost:3000",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers.get("access-control-allow-origin"),
            "*",
        )
