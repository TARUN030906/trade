"""
Authentication router — handles login, registration, password workflow, email verification, and OAuth actions.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response, Cookie, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from config import settings
from core.security import create_access_token, decode_token
from core.dependencies.auth import get_current_user, oauth2_scheme
from core.services.identity_service import IdentityService
from core.services.session_service import SessionService
from core.services.oauth_service import OAuthService
from core.schemas.identity import (
    TokenResponse, ChangePasswordRequest, ResetPasswordRequest, RequestPasswordResetRequest,
    ResendVerificationRequest
)
from core.schemas.models import UserCreate, UserResponse
from core.middleware.rate_limit import limiter

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.RATE_LIMIT_REGISTER)
async def register(
    request: Request,
    payload: UserCreate,
    db: AsyncSession = Depends(get_db_session),
):
    identity_service = IdentityService(db)
    user = await identity_service.register_user(
        username=payload.username,
        email=payload.email,
        password=payload.password,
    )
    await db.commit()
    return user


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_LOGIN)
async def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    # Retrieve remember_me option from headers or payload if any
    remember_me = request.headers.get("X-Remember-Me") == "true"

    from core.services.auth import AuthService
    auth_service = AuthService(db, redis_client)
    user = await auth_service.authenticate_user(form_data.username, form_data.password)

    access_token = create_access_token({"sub": str(user.id)})

    # Request header analytics
    device_info = {
        "ip_address": request.client.host if request.client else "127.0.0.1",
        "user_agent": request.headers.get("User-Agent", "Unknown"),
        "device_name": request.headers.get("X-Device-Name", "Generic Web Client"),
    }

    session_service = SessionService(db, redis_client)
    session, refresh_token = await session_service.create_session(
        user_id=user.id,
        access_token=access_token,
        remember_me=remember_me,
        device_info=device_info,
    )

    await db.commit()

    # Store refresh token in secure HttpOnly cookie
    refresh_max_age = (
        settings.REMEMBER_ME_REFRESH_EXPIRE_DAYS * 86400
        if remember_me
        else settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=refresh_max_age,
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name or user.username,
            "avatar_url": user.avatar_url,
        },
    }


@router.post("/logout")
async def logout(
    response: Response,
    current_token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    if current_token:
        session_service = SessionService(db, redis_client)
        # Handle cases where Authorization Bearer prefix exists
        clean_token = current_token.split(" ")[1] if current_token.startswith("Bearer ") else current_token
        await session_service.revoke_session(clean_token)
        await db.commit()

    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}


@router.post("/refresh")
async def refresh_token(
    response: Response,
    refresh_token: Optional[str] = Cookie(None),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token cookie missing",
        )

    session_service = SessionService(db, redis_client)
    new_access, new_refresh = await session_service.rotate_refresh_token(refresh_token)
    await db.commit()

    # Set new cookie
    response.set_cookie(
        key="refresh_token",
        value=new_refresh,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )

    return {"access_token": new_access, "token_type": "bearer"}


@router.post("/verify-email")
async def verify_email(
    token: str,
    db: AsyncSession = Depends(get_db_session),
):
    identity_service = IdentityService(db)
    await identity_service.verify_email(token)
    await db.commit()
    return {"message": "Email verified successfully"}


@router.post("/resend-verification")
async def resend_verification(
    payload: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db_session),
):
    identity_service = IdentityService(db)
    await identity_service.resend_verification_email(payload.email)
    await db.commit()
    return {"message": "Verification link sent if email exists"}


@router.post("/request-password-reset")
@limiter.limit(settings.RATE_LIMIT_PASSWORD_RESET)
async def request_password_reset(
    request: Request,
    payload: RequestPasswordResetRequest,
    db: AsyncSession = Depends(get_db_session),
):
    identity_service = IdentityService(db)
    await identity_service.request_password_reset(payload.email)
    await db.commit()
    return {"message": "Password reset instructions sent if email exists"}


@router.post("/reset-password")
async def reset_password(
    payload: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db_session),
):
    identity_service = IdentityService(db)
    await identity_service.reset_password(payload.token, payload.new_password)
    await db.commit()
    return {"message": "Password reset successfully"}


@router.post("/change-password")
async def change_password(
    payload: ChangePasswordRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    identity_service = IdentityService(db)
    await identity_service.change_password(
        user=current_user,
        old_password=payload.old_password,
        new_password=payload.new_password,
    )
    await db.commit()
    return {"message": "Password changed successfully"}


@router.delete("/account")
async def deactivate_account(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    # Revoke sessions first
    session_service = SessionService(db, redis_client)
    await session_service.revoke_all_sessions(current_user.id)

    identity_service = IdentityService(db)
    await identity_service.deactivate_account(current_user.id)
    await db.commit()
    return {"message": "Account deactivated and logged out"}


# ------------------------------------------------------------------
# OAuth Redirect & Callbacks
# ------------------------------------------------------------------

@router.get("/oauth/{provider}")
async def oauth_redirect(
    provider: str,
    state: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session),
):
    oauth_service = OAuthService(db)
    state_str = state or "default"
    auth_url = oauth_service.get_authorization_url(provider, state_str)
    return {"authorization_url": auth_url}


@router.get("/oauth/{provider}/callback", response_model=TokenResponse)
async def oauth_callback(
    provider: str,
    code: str,
    response: Response,
    request: Request,
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    oauth_service = OAuthService(db)
    user = await oauth_service.handle_callback(provider, code)

    # Issue access / refresh tokens
    access_token = create_access_token({"sub": str(user.id)})
    device_info = {
        "ip_address": request.client.host if request.client else "127.0.0.1",
        "user_agent": request.headers.get("User-Agent", "Unknown"),
        "device_name": f"{provider.capitalize()} OAuth Login",
    }

    session_service = SessionService(db, redis_client)
    session, refresh_token = await session_service.create_session(
        user_id=user.id,
        access_token=access_token,
        remember_me=True,
        device_info=device_info,
    )
    await db.commit()

    # Cookie details
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REMEMBER_ME_REFRESH_EXPIRE_DAYS * 86400,
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name or user.username,
            "avatar_url": user.avatar_url,
        },
    }
