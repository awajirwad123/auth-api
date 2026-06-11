# auth-api

A stateless JSON Web Token authentication service built with Python and Flask.


## Architecture Diagram

![auth-api architecture diagram](docs/architecture.png)

*JWT authentication flow: client → auth-api → Postgres/Redis, JWKS served to consumers*

## Purpose

`auth-api` handles all authentication and session management for the platform.
It issues signed JWT access tokens (15-minute TTL) and rotating refresh tokens (7-day TTL).
Every other service validates tokens against the public key exposed at `/auth/.well-known/jwks`.

## Architecture

The service is intentionally thin — it owns user identity but delegates profile data to `user-api`.

```mermaid
sequenceDiagram
    participant Client
    participant auth-api
    participant user-api
    participant Postgres

    Client->>auth-api: POST /auth/login {email, password}
    auth-api->>Postgres: SELECT user WHERE email=?
    Postgres-->>auth-api: user row
    auth-api->>auth-api: bcrypt.verify(password, hash)
    auth-api->>user-api: GET /users/{id}/profile
    user-api-->>auth-api: {name, roles}
    auth-api-->>Client: {access_token, refresh_token, expires_in}
```

## Key Design Rules

- Passwords are stored using bcrypt (cost factor 12). Plain-text storage is forbidden.
- Access tokens expire after 15 minutes. Refresh tokens expire after 7 days.
- A revoked refresh token must return 401 on the next refresh attempt.
- Failed login attempts are rate-limited: 5 attempts per minute per IP.
- All tokens are RS256-signed; symmetric HS256 is not allowed in production.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /auth/login | Exchange credentials for tokens |
| POST | /auth/logout | Revoke refresh token |
| POST | /auth/refresh | Obtain new access token using refresh token |
| GET  | /auth/.well-known/jwks | Public key for token validation |
| GET  | /users/{id} | Get user profile (requires valid access token) |

## Dependencies

Managed via `requirements.txt`. Key dependencies:
- Flask — HTTP framework
- PyJWT — JWT encode/decode
- bcrypt — password hashing
- SQLAlchemy — ORM for Postgres user store
- pydantic — request/response validation

## Team

Team: platform | Component type: api | Language: Python

## Running

```bash
pip install -r requirements.txt
flask run --port 5001
```
