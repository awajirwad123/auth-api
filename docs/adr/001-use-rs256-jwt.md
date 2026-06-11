# ADR-001: Use RS256 JWT for Token Signing

**Status:** Accepted  
**Date:** 2025-11-05  
**Deciders:** platform-team, security-team

## Context

The previous implementation used HS256 (symmetric HMAC) signing. Any service that needed
to validate tokens also needed access to the shared secret, creating a key-distribution
problem as the number of services grew.

## Decision

Switch to RS256 (asymmetric RSA). The private key is held exclusively by auth-api.
All other services fetch the public key from the JWKS endpoint and cache it locally.

## Consequences

- **Good:** No shared secret distribution. Services can validate tokens offline after
  the first JWKS fetch.
- **Good:** Key rotation is possible without coordinated secret updates across all services.
- **Bad:** Slightly larger token size (RSA signature ~256 bytes vs ~32 bytes for HS256).
- **Bad:** auth-api must manage RSA key pair lifecycle (rotation, revocation).

## Alternatives Considered

- **Keep HS256 + Vault** — rejected; adds operational complexity for key distribution.
- **Use opaque tokens + introspection** — rejected; would require every service to call
  auth-api on every request, creating a single point of failure.
