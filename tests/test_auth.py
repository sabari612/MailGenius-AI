"""Tests for JWT authentication."""

from backend.auth import create_access_token, verify_password, hash_password, verify_token


class TestJWTAuth:
    def test_create_and_verify_token(self):
        token = create_access_token({"sub": "test@example.com", "email": "test@example.com"})
        payload = verify_token(token)
        assert payload is not None
        assert payload["email"] == "test@example.com"

    def test_invalid_token(self):
        assert verify_token("invalid.token.here") is None

    def test_password_hashing(self):
        hashed = hash_password("secret123")
        assert verify_password("secret123", hashed) is True
        assert verify_password("wrong", hashed) is False
