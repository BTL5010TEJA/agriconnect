import unittest

from flask import Flask
from flask_login import LoginManager

from irrigation_api import irrigation_api


class AuthenticatedUser:
    is_authenticated = True

    def get_id(self):
        return "test-user"


class IrrigationApiTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.config["SECRET_KEY"] = "test-only-key"
        login_manager = LoginManager(app)
        login_manager.login_view = "test_login"

        @app.route("/test-login")
        def test_login():
            return "login required", 401

        @login_manager.request_loader
        def load_user(request):
            if request.headers.get("Authorization") == "test-token":
                return AuthenticatedUser()
            return None

        app.register_blueprint(irrigation_api)
        self.client = app.test_client()
        self.headers = {"Authorization": "test-token"}
        self.payload = {
            "area_m2": 10000,
            "et0_mm_day": 5,
            "kc": 1,
            "kc_source": "Reviewed source",
            "effective_rainfall_mm": 0,
            "irrigation_efficiency": 1,
        }

    def test_authenticated_request_returns_baseline(self):
        response = self.client.post(
            "/api/v1/irrigation/recommendations",
            json=self.payload,
            headers=self.headers,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["water_volume_m3"], 50.0)

    def test_unauthenticated_request_is_redirected_to_login(self):
        response = self.client.post(
            "/api/v1/irrigation/recommendations", json=self.payload
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/test-login", response.headers["Location"])

    def test_invalid_input_returns_json_error(self):
        payload = dict(self.payload, irrigation_efficiency=0)
        response = self.client.post(
            "/api/v1/irrigation/recommendations",
            json=payload,
            headers=self.headers,
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("irrigation_efficiency", response.json["error"])

    def test_non_json_request_is_rejected(self):
        response = self.client.post(
            "/api/v1/irrigation/recommendations",
            data="not json",
            headers=self.headers,
        )

        self.assertEqual(response.status_code, 415)


if __name__ == "__main__":
    unittest.main()
