"""
Pytest unit tests for auth-api authentication endpoints.
Tests login, logout, token refresh, and rate limiting.
"""
import pytest


class TestLogin:
    def test_login_valid_credentials_returns_token_pair(self, client):
        response = client.post("/auth/login", json={
            "email": "user@example.com",
            "password": "secureP@ss123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["expires_in"] == 900

    def test_login_invalid_password_returns_401(self, client):
        response = client.post("/auth/login", json={
            "email": "user@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401

    def test_login_unknown_email_returns_401(self, client):
        response = client.post("/auth/login", json={
            "email": "nobody@example.com",
            "password": "whatever"
        })
        assert response.status_code == 401

    def test_login_short_password_rejected_at_boundary(self, client):
        response = client.post("/auth/login", json={
            "email": "user@example.com",
            "password": "short"
        })
        assert response.status_code == 422


class TestLogout:
    def test_logout_with_valid_refresh_token_returns_204(self, client, auth_tokens):
        response = client.post("/auth/logout", json={
            "refresh_token": auth_tokens["refresh_token"]
        })
        assert response.status_code == 204

    def test_logout_with_revoked_token_returns_401(self, client, revoked_token):
        response = client.post("/auth/logout", json={
            "refresh_token": revoked_token
        })
        assert response.status_code == 401


class TestRefresh:
    def test_refresh_returns_new_token_pair(self, client, auth_tokens):
        response = client.post("/auth/refresh", json={
            "refresh_token": auth_tokens["refresh_token"]
        })
        assert response.status_code == 200
        new_tokens = response.json()
        assert new_tokens["access_token"] != auth_tokens["access_token"]

    def test_refresh_old_token_rejected_after_rotation(self, client, auth_tokens):
        client.post("/auth/refresh", json={"refresh_token": auth_tokens["refresh_token"]})
        response = client.post("/auth/refresh", json={
            "refresh_token": auth_tokens["refresh_token"]
        })
        assert response.status_code == 401


class TestRateLimit:
    def test_rate_limit_triggered_after_five_failures(self, client):
        for _ in range(5):
            client.post("/auth/login", json={"email": "x@x.com", "password": "wrong"})
        response = client.post("/auth/login", json={"email": "x@x.com", "password": "wrong"})
        assert response.status_code == 429
