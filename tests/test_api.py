"""Tests for FastAPI endpoints."""

class TestHealthEndpoints:
    def test_health(self, api_client):
        response = api_client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_ready(self, api_client):
        response = api_client.get("/ready")
        assert response.status_code == 200


class TestAuthEndpoints:
    def test_login_success(self, api_client):
        response = api_client.post(
            "/auth/login",
            json={"email": "demo@mailgenius.ai", "password": "demo"},
        )
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_failure(self, api_client):
        response = api_client.post(
            "/auth/login",
            json={"email": "wrong@example.com", "password": "wrong"},
        )
        assert response.status_code == 401

    def test_me_requires_auth(self, api_client):
        response = api_client.get("/auth/me")
        assert response.status_code == 401

    def test_me_with_token(self, api_client, auth_headers):
        response = api_client.get("/auth/me", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["authenticated"] is True


class TestEmailEndpoints:
    def test_compose_requires_auth(self, api_client):
        response = api_client.post(
            "/api/v1/emails/compose",
            json={"purpose": "Test", "key_points": "Point 1"},
        )
        assert response.status_code == 401

    def test_compose_with_auth(self, api_client, auth_headers, mock_llm_service):
        from unittest.mock import patch
        with patch("services.email_service.LLMService") as mock_cls:
            instance = mock_cls.return_value
            instance.generate.return_value = "Subject: Hi\n\nBody"
            from services.email_service import EmailService
            with patch("backend.routes.emails.EmailService", return_value=EmailService(mock_llm_service)):
                response = api_client.post(
                    "/api/v1/emails/compose",
                    headers=auth_headers,
                    json={"purpose": "Test", "key_points": "Point 1", "recipient": "Jane", "tone": "Professional"},
                )
        assert response.status_code == 200
        assert "content" in response.json()

    def test_scam_analysis(self, api_client, auth_headers, mock_llm_service):
        from unittest.mock import patch
        mock_llm_service.generate.return_value = '{"scam_probability": 10, "risk_level": "Low", "indicators": {}, "verdict": "Safe", "recommendations": []}'
        with patch("backend.routes.emails.ScamDetectorService") as mock_cls:
            from services.scam_detector_service import ScamDetectorService
            mock_cls.return_value = ScamDetectorService(mock_llm_service)
            response = api_client.post(
                "/api/v1/emails/analyze/scam",
                headers=auth_headers,
                json={"content": "Hello, this is a normal email."},
            )
        assert response.status_code == 200
        assert "scam_probability" in response.json()

    def test_coach_analysis(self, api_client, auth_headers, mock_llm_json_scores, mock_llm_service):
        from unittest.mock import patch
        mock_llm_service.generate.return_value = mock_llm_json_scores
        with patch("backend.routes.emails.WritingCoachService") as mock_cls:
            from services.writing_coach_service import WritingCoachService
            mock_cls.return_value = WritingCoachService(mock_llm_service)
            response = api_client.post(
                "/api/v1/emails/analyze/coach",
                headers=auth_headers,
                json={"content": "Dear team, please review."},
            )
        assert response.status_code == 200
        assert len(response.json()["scores"]) == 5
