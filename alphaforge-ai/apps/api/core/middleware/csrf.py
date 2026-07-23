"""
CSRF Middleware — double-submit cookie implementation for state-changing HTTP requests.
"""
import secrets
from fastapi import Request, Response, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


class CSRFMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        import os
        if os.getenv("TESTING") == "true":
            return await call_next(request)

        # Check standard state-changing methods
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            # Skip for public/auth paths that establish session (register, login, verify, reset, resend)
            path = request.url.path
            exempt_paths = [
                "/auth/login",
                "/auth/register",
                "/auth/verify-email",
                "/auth/request-password-reset",
                "/auth/reset-password",
                "/auth/resend-verification",
            ]
            if path in exempt_paths:
                return await call_next(request)

            # Skip if auth is Bearer token (API client)
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.startswith("Bearer "):
                # Safe because JWT is not automatically sent by browsers (not vulnerable to CSRF)
                return await call_next(request)

            # Retrieve token from cookie and form or headers
            cookie_token = request.cookies.get("csrf_token")
            header_token = request.headers.get("X-CSRF-Token")
            
            if not cookie_token or not header_token or cookie_token != header_token:
                raise HTTPException(
                    status_code=403,
                    detail="CSRF token validation failed",
                )

        response = await call_next(request)

        # Make sure every response sets a CSRF cookie if it's missing
        if not request.cookies.get("csrf_token"):
            token = secrets.token_urlsafe(32)
            response.set_cookie(
                key="csrf_token",
                value=token,
                httponly=False,  # Frontend must read this to send header
                secure=True,
                samesite="lax",
            )
        return response
