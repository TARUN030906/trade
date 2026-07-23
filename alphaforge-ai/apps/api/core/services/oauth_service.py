"""
OAuthService — Google, GitHub, Microsoft OAuth2. Provider-agnostic design.
"""
import uuid
import logging
import secrets
from typing import Optional, Dict, Any
from datetime import datetime, timezone, timedelta

import httpx
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from core.models.foundation import User, OAuthAccount, UserPreferences, NotificationPreferences, Organization, Workspace, WorkspaceMember, Role

logger = logging.getLogger(__name__)

PROVIDERS = {
    "google": {
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "userinfo_url": "https://www.googleapis.com/oauth2/v3/userinfo",
        "scopes": "openid email profile",
        "client_id_key": "GOOGLE_CLIENT_ID",
        "client_secret_key": "GOOGLE_CLIENT_SECRET",
    },
    "github": {
        "auth_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "userinfo_url": "https://api.github.com/user",
        "scopes": "read:user user:email",
        "client_id_key": "GITHUB_CLIENT_ID",
        "client_secret_key": "GITHUB_CLIENT_SECRET",
    },
    "microsoft": {
        "auth_url": f"https://login.microsoftonline.com/{settings.MICROSOFT_TENANT_ID}/oauth2/v2.0/authorize",
        "token_url": f"https://login.microsoftonline.com/{settings.MICROSOFT_TENANT_ID}/oauth2/v2.0/token",
        "userinfo_url": "https://graph.microsoft.com/v1.0/me",
        "scopes": "openid email profile User.Read",
        "client_id_key": "MICROSOFT_CLIENT_ID",
        "client_secret_key": "MICROSOFT_CLIENT_SECRET",
    },
}


class OAuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _get_provider_config(self, provider: str) -> Dict[str, Any]:
        if provider not in PROVIDERS:
            raise HTTPException(status_code=400, detail=f"Unknown OAuth provider: {provider}")
        return PROVIDERS[provider]

    def get_authorization_url(self, provider: str, state: str) -> str:
        cfg = self._get_provider_config(provider)
        client_id = getattr(settings, cfg["client_id_key"], "")
        if not client_id:
            raise HTTPException(
                status_code=503,
                detail=f"{provider} OAuth is not configured on this server",
            )
        redirect_uri = f"{settings.FRONTEND_URL}/auth/{provider}/callback"
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": cfg["scopes"],
            "response_type": "code",
            "state": state,
        }
        if provider == "google":
            params["access_type"] = "offline"
            params["prompt"] = "consent"
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{cfg['auth_url']}?{query}"

    async def _exchange_code(self, provider: str, code: str) -> Dict[str, Any]:
        cfg = self._get_provider_config(provider)
        client_id = getattr(settings, cfg["client_id_key"], "")
        client_secret = getattr(settings, cfg["client_secret_key"], "")
        redirect_uri = f"{settings.FRONTEND_URL}/auth/{provider}/callback"

        async with httpx.AsyncClient() as client:
            headers = {"Accept": "application/json"} if provider == "github" else {}
            resp = await client.post(
                cfg["token_url"],
                data={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "grant_type": "authorization_code",
                },
                headers=headers,
                timeout=10.0,
            )
            if resp.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to exchange OAuth code")
            return resp.json()

    async def _fetch_userinfo(self, provider: str, access_token: str) -> Dict[str, Any]:
        cfg = self._get_provider_config(provider)
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {access_token}"}
            if provider == "github":
                headers["Accept"] = "application/vnd.github+json"
            resp = await client.get(cfg["userinfo_url"], headers=headers, timeout=10.0)
            if resp.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to fetch OAuth user info")
            user_data = resp.json()

            # GitHub needs separate email call if email is private
            if provider == "github" and not user_data.get("email"):
                email_resp = await client.get(
                    "https://api.github.com/user/emails", headers=headers, timeout=10.0
                )
                if email_resp.status_code == 200:
                    emails = email_resp.json()
                    primary = next((e for e in emails if e.get("primary")), None)
                    if primary:
                        user_data["email"] = primary["email"]
            return user_data

    def _normalize_userinfo(self, provider: str, data: Dict[str, Any]) -> Dict[str, str]:
        if provider == "google":
            return {
                "provider_user_id": data.get("sub", ""),
                "email": data.get("email", ""),
                "display_name": data.get("name", ""),
                "avatar_url": data.get("picture", ""),
            }
        elif provider == "github":
            return {
                "provider_user_id": str(data.get("id", "")),
                "email": data.get("email", ""),
                "display_name": data.get("name") or data.get("login", ""),
                "avatar_url": data.get("avatar_url", ""),
            }
        elif provider == "microsoft":
            return {
                "provider_user_id": data.get("id", ""),
                "email": data.get("mail") or data.get("userPrincipalName", ""),
                "display_name": data.get("displayName", ""),
                "avatar_url": "",
            }
        return {}

    async def handle_callback(self, provider: str, code: str) -> User:
        """Exchange code → tokens → user info → upsert User + OAuthAccount."""
        tokens = await self._exchange_code(provider, code)
        access_token = tokens.get("access_token", "")
        if not access_token:
            raise HTTPException(status_code=400, detail="No access_token in OAuth response")

        raw_info = await self._fetch_userinfo(provider, access_token)
        info = self._normalize_userinfo(provider, raw_info)

        provider_user_id = info.get("provider_user_id", "")
        email = info.get("email", "")
        display_name = info.get("display_name", "")
        avatar_url = info.get("avatar_url", "")

        if not email:
            raise HTTPException(status_code=400, detail="Could not retrieve email from OAuth provider")

        # Find or create OAuthAccount
        res = await self.db.execute(
            select(OAuthAccount).where(
                OAuthAccount.provider == provider,
                OAuthAccount.provider_user_id == provider_user_id,
            )
        )
        oauth_account = res.scalars().first()

        if oauth_account:
            # Update tokens
            oauth_account.access_token = access_token
            oauth_account.raw_data = raw_info
            await self.db.flush()
            # Load user
            user_res = await self.db.execute(select(User).where(User.id == oauth_account.user_id))
            user = user_res.scalars().first()
            if not user or user.is_deleted:
                raise HTTPException(status_code=401, detail="User account not found")
            return user

        # Check if email already registered (link accounts)
        user_res = await self.db.execute(select(User).where(User.email == email))
        user = user_res.scalars().first()

        if not user:
            # Auto-register
            username = f"{display_name.lower().replace(' ', '_')}_{str(uuid.uuid4())[:6]}"
            user = User(
                username=username,
                email=email,
                display_name=display_name,
                avatar_url=avatar_url,
                is_active=True,
                is_email_verified=True,  # OAuth email is pre-verified
            )
            self.db.add(user)
            await self.db.flush()

            # Preferences
            prefs = UserPreferences(user_id=user.id, theme="dark", timezone="Asia/Kolkata", language="en")
            notif = NotificationPreferences(user_id=user.id)
            self.db.add(prefs)
            self.db.add(notif)

            # Personal org + workspace
            owner_role_res = await self.db.execute(select(Role).where(Role.name == "owner"))
            owner_role = owner_role_res.scalars().first()
            if not owner_role:
                owner_role = Role(name="owner", description="Owner role", is_system=True)
                self.db.add(owner_role)
                await self.db.flush()

            org = Organization(
                name=f"{display_name}'s Organization",
                slug=f"{username}-{str(user.id)[:8]}",
                owner_id=user.id,
            )
            self.db.add(org)
            await self.db.flush()

            workspace = Workspace(
                name="Default Workspace",
                description="My primary trading workspace",
                organization_id=org.id,
            )
            self.db.add(workspace)
            await self.db.flush()

            self.db.add(
                WorkspaceMember(workspace_id=workspace.id, user_id=user.id, role_id=owner_role.id)
            )
            await self.db.flush()

        # Create OAuthAccount link
        new_oauth = OAuthAccount(
            user_id=user.id,
            provider=provider,
            provider_user_id=provider_user_id,
            provider_email=email,
            access_token=access_token,
            raw_data=raw_info,
        )
        self.db.add(new_oauth)
        await self.db.flush()
        return user
