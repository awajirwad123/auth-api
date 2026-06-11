# Architecture — auth-api

## Component Overview

auth-api is the single source of truth for user identity across the platform.
No other service stores passwords. All services validate tokens using the JWKS endpoint.

## Flow: Login

```mermaid
flowchart TD
    A[Client] -->|POST /auth/login| B[auth-api]
    B --> C{User in DB?}
    C -- No --> D[401 Unauthorized]
    C -- Yes --> E{Password valid?}
    E -- No --> F{Attempt limit exceeded?}
    F -- Yes --> G[429 Rate Limited]
    F -- No --> D
    E -- Yes --> H[Issue RS256 access token]
    H --> I[Issue opaque refresh token]
    I --> J[Store refresh token hash in Postgres]
    J --> K[200 TokenPair]
```

## Flow: Token Validation by Other Services

```mermaid
sequenceDiagram
    participant Service
    participant auth-api
    Service->>auth-api: GET /auth/.well-known/jwks
    auth-api-->>Service: {keys: [...RSA public key...]}
    Note over Service: Cache JWKS with 1h TTL
    Service->>Service: jwt.decode(token, public_key, algorithms=["RS256"])
```

## Database Schema

The service uses a single Postgres database with three tables:
- `users` — identity records (email, bcrypt hash, roles)
- `refresh_tokens` — issued refresh tokens (hashed, TTL, revocation flag)
- `login_attempts` — per-IP rate limiting log

## Downstream Dependencies

auth-api calls:
- `user-api` — to fetch profile data (name, roles) after successful authentication
- `redis` — for rate-limit sliding window counters

## Business Rules

1. Passwords must be at least 8 characters. Shorter passwords are rejected at the API boundary.
2. bcrypt cost factor must be 12 or higher. Lower factors are rejected at startup.
3. Access tokens expire in 900 seconds (15 minutes). This is not configurable at runtime.
4. Refresh tokens are single-use and rotated on every successful refresh call.
5. A user account is locked after 10 failed login attempts in 24 hours.
