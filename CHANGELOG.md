# Changelog

All notable changes to auth-api are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.4.0] - 2026-04-10
### Added
- Rate limiting on /auth/login: 5 attempts per minute per IP using Redis sliding window.
- JWKS endpoint /auth/.well-known/jwks for external token validation.

### Changed
- Switched from HS256 to RS256 token signing. Existing HS256 tokens will be rejected.
- Refresh token TTL increased from 3 days to 7 days.

## [2.3.1] - 2026-02-14
### Fixed
- Refresh tokens were not invalidated on logout in Redis-unavailable mode.
- Password validation rejected valid passwords containing special characters.

## [2.3.0] - 2026-01-20
### Added
- GET /users/{id} endpoint delegating to user-api for profile enrichment.
- Structured JSON logging via structlog.

## [2.2.0] - 2025-11-05
### Added
- Alembic migrations replacing raw SQL bootstrapping.
- bcrypt cost factor raised from 10 to 12.

## [2.0.0] - 2025-08-01
### Breaking
- API versioning removed from URL paths (was /v1/auth/*).
- Response shape changed: `token` renamed to `access_token`.
