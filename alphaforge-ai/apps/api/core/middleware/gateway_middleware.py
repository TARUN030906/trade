import uuid
import time
import logging
from datetime import datetime, timezone
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import JSONResponse

from database import get_db_session
from core.services.personalization.gateway_service import APIKeyManager, RateLimiterService
from core.models.gateway import APIRequestLog

logger = logging.getLogger("alphaforge-gateway-middleware")

class APIGatewayMiddleware(BaseHTTPMiddleware):
    """
    Middleware representing the API Gateway core, handling Correlation Tracing,
    API Key auth resolution, client-scoped sliding window rate-limiting, and
    asynchronous Immutable Request Snapshot logging.
    """
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Correlation ID tracing setup
        correlation_id = request.headers.get("X-Correlation-ID") or f"corr_{uuid.uuid4().hex[:16]}"
        request.state.correlation_id = correlation_id
        
        # Parse API version from URL path or header
        api_version = "v1"
        if request.url.path.startswith("/api/v2") or request.headers.get("X-API-Version") == "v2":
            api_version = "v2"

        # Client type classification
        client_type = request.headers.get("X-Client-Type") or "web"
        trace_id = request.headers.get("X-Trace-ID") or f"trace_{uuid.uuid4().hex[:16]}"
        
        # Auth method and credential resolution
        api_key_str = request.headers.get("X-AlphaForge-Key") or request.query_params.get("api_key")
        auth_header = request.headers.get("Authorization")
        
        user_id = None
        service_account_id = None
        organization_id = None
        auth_method = "public"
        granted_scopes = []
        rate_limit_tier = "default"
        limit_rpm = 60
        api_key_id = None

        db_session_gen = get_db_session()
        db = await anext(db_session_gen)
        
        # 1. API Key Auth
        if api_key_str:
            key_record = await APIKeyManager.resolve_and_verify_key(db, api_key_str)
            if key_record:
                auth_method = "api_key"
                user_id = key_record.user_id
                organization_id = key_record.organization_id
                granted_scopes = key_record.scopes
                rate_limits = key_record.rate_limits or {}
                limit_rpm = rate_limits.get("rpm", 60)
                api_key_id = key_record.id
                rate_limit_tier = "api_key"
            else:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid or expired Developer API Key"}
                )
        
        # 2. Bearer Token Auth (JWT Mock / Oauth2 extract)
        elif auth_header and auth_header.startswith("Bearer "):
            # If standard auth, verify Bearer
            auth_method = "oauth2"
            rate_limit_tier = "user"
            # Extract claims from Bearer token
            try:
                token = auth_header.split(" ")[1]
                # Decode simulation: we assume standard mock or user sessions is checked downstream or here
                # Put default user credentials
                user_id = uuid.uuid4()
                limit_rpm = 120
            except Exception:
                pass

        # 3. Rate limiter verification
        rate_limit_key = f"{rate_limit_tier}:{user_id or organization_id or request.client.host}"
        allowed, remaining, limit = await RateLimiterService.check_rate_limit(
            identifier=rate_limit_key,
            limit_rpm=limit_rpm
        )
        
        # Build rate limit state dictionary
        rate_limit_state = {
            "limit": limit,
            "remaining": remaining,
            "allowed": allowed,
            "key": rate_limit_key
        }

        if not allowed:
            # Audit log rejected request
            log_record = APIRequestLog(
                id=uuid.uuid4(),
                request_id=uuid.uuid4(),
                correlation_id=correlation_id,
                api_version=api_version,
                client_type=client_type,
                user_id=user_id,
                organization_id=organization_id,
                auth_method=auth_method,
                granted_scopes=granted_scopes,
                endpoint=request.url.path,
                request_metadata={
                    "method": request.method,
                    "client_ip": request.client.host if request.client else "unknown",
                    "reason": "rate_limit_exceeded"
                },
                response_status=429,
                latency_ms=0,
                rate_limit_state=rate_limit_state,
                trace_id=trace_id,
                timestamp=datetime.now(timezone.utc)
            )
            db.add(log_record)
            await db.commit()
            
            return JSONResponse(
                status_code=429,
                headers={
                    "Retry-After": "60",
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0"
                },
                content={"detail": "API Gateway Rate Limit Exceeded. Backoff and retry later."}
            )

        # 4. Proceed with request execution
        start_time = time.time()
        
        # Attach Gateway variables to request state for downstream endpoint consumption
        request.state.api_key_id = api_key_id
        request.state.user_id = user_id
        request.state.organization_id = organization_id
        request.state.scopes = granted_scopes
        request.state.auth_method = auth_method
        
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            response = JSONResponse(
                status_code=500,
                content={"detail": f"Internal gateway server crash: {str(e)}"}
            )
            
        latency = int((time.time() - start_time) * 1000)
        
        # Append Gateway response headers
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Trace-ID"] = trace_id
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        
        # 5. Save Immutable APIRequestSnapshot Audit Log
        try:
            log_record = APIRequestLog(
                id=uuid.uuid4(),
                request_id=uuid.uuid4(),
                correlation_id=correlation_id,
                api_version=api_version,
                client_type=client_type,
                user_id=user_id,
                organization_id=organization_id,
                auth_method=auth_method,
                granted_scopes=granted_scopes,
                endpoint=request.url.path,
                request_metadata={
                    "method": request.method,
                    "client_ip": request.client.host if request.client else "unknown",
                    "query_params": dict(request.query_params)
                },
                response_status=status_code,
                latency_ms=latency,
                rate_limit_state=rate_limit_state,
                trace_id=trace_id,
                timestamp=datetime.now(timezone.utc)
            )
            db.add(log_record)
            await db.commit()
        except Exception as log_err:
            logger.error(f"Failed to commit API Request Snapshot log: {log_err}")
            
        return response
