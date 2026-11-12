from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

VERIFY = "google.oauth2.id_token.verify_oauth2_token"
IDINFO = {"email": "dev@example.com", "name": "Dev Example"}


@override_settings(GOOGLE_CLIENT_ID="test-client", LOGIN_REDIRECT_URL="/home/")
class CallbackRedirectTests(TestCase):
    def post(self, next_url=None, **extra):
        data = {"credential": "jwt"}
        if next_url is not None:
            data["next"] = next_url
        with patch(VERIFY, return_value=IDINFO):
            return self.client.post("/accounts/google/callback/", data, **extra)

    def test_no_next_goes_to_login_redirect_url(self):
        self.assertEqual(self.post()["Location"], "/home/")

    def test_local_next_is_followed(self):
        self.assertEqual(self.post("/dashboard/?tab=1")["Location"], "/dashboard/?tab=1")

    def test_same_host_absolute_next_is_followed(self):
        self.assertEqual(self.post("http://testserver/x/")["Location"], "http://testserver/x/")

    def test_other_hosts_are_ignored(self):
        for bad in (
            "https://evil.example/",
            "//evil.example/",
            "/\\evil.example/",
            "\\\\evil.example",
            "https:evil.example",
            "javascript:alert(1)",
            " https://evil.example/",
            "http://testserver.evil.example/",
        ):
            with self.subTest(bad=bad):
                self.assertEqual(self.post(bad)["Location"], "/home/")

    def test_http_next_refused_on_https_request(self):
        resp = self.post("http://testserver/x/", secure=True)
        self.assertEqual(resp["Location"], "/home/")

    def test_user_is_still_logged_in(self):
        self.post("https://evil.example/")
        self.assertTrue(get_user_model().objects.filter(email="dev@example.com").exists())
        self.assertIn("_auth_user_id", self.client.session)
