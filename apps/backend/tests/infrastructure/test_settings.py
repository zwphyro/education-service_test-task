from django.conf import settings
from django.test import SimpleTestCase, override_settings


class SettingsTests(SimpleTestCase):
    @override_settings(
        BACKEND_QUESTION_TIMEOUT_SECONDS=42, ML_SERVICE_TIMEOUT_SECONDS=17.0
    )
    def test_timeout_settings_use_expected_units(self) -> None:
        self.assertEqual(settings.BACKEND_QUESTION_TIMEOUT_SECONDS, 42)
        self.assertEqual(settings.ML_SERVICE_TIMEOUT_SECONDS, 17.0)
