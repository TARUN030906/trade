"""
ProfileService — handles user profile updates, layout/app settings, timezone, notifications.
"""
import uuid
import logging
from typing import Dict, Any, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from core.models.foundation import User, UserPreferences, NotificationPreferences

logger = logging.getLogger(__name__)


class ProfileService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_profile(self, user_id: uuid.UUID) -> Dict[str, Any]:
        user_res = await self.db.execute(select(User).where(User.id == user_id))
        user = user_res.scalars().first()
        if not user or user.is_deleted:
            raise HTTPException(status_code=404, detail="User not found")

        prefs_res = await self.db.execute(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        prefs = prefs_res.scalars().first()

        notif_res = await self.db.execute(
            select(NotificationPreferences).where(
                NotificationPreferences.user_id == user_id
            )
        )
        notif = notif_res.scalars().first()

        return {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name or user.username,
            "avatar_url": user.avatar_url,
            "is_email_verified": user.is_email_verified,
            "language": user.language,
            "accessibility_options": user.accessibility_options or {},
            "preferences": {
                "theme": prefs.theme if prefs else "dark",
                "timezone": prefs.timezone if prefs else "Asia/Kolkata",
                "language": prefs.language if prefs else "en",
                "extra_data": (prefs.extra_data if prefs else None) or {},
            },
            "notification_preferences": {
                "email_enabled": notif.email_enabled if notif else True,
                "push_enabled": notif.push_enabled if notif else True,
                "sms_enabled": notif.sms_enabled if notif else False,
                "trade_alerts": notif.trade_alerts if notif else True,
                "price_alerts": notif.price_alerts if notif else True,
                "news_alerts": notif.news_alerts if notif else False,
                "system_alerts": notif.system_alerts if notif else True,
            } if notif else {
                "email_enabled": True,
                "push_enabled": True,
                "sms_enabled": False,
                "trade_alerts": True,
                "price_alerts": True,
                "news_alerts": False,
                "system_alerts": True,
            },
        }

    async def update_profile(
        self,
        user_id: uuid.UUID,
        display_name: Optional[str] = None,
        avatar_url: Optional[str] = None,
        language: Optional[str] = None,
        accessibility_options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        user_res = await self.db.execute(select(User).where(User.id == user_id))
        user = user_res.scalars().first()
        if not user or user.is_deleted:
            raise HTTPException(status_code=404, detail="User not found")

        if display_name is not None:
            user.display_name = display_name
        if avatar_url is not None:
            user.avatar_url = avatar_url
        if language is not None:
            user.language = language
        if accessibility_options is not None:
            user.accessibility_options = accessibility_options

        await self.db.flush()
        return await self.get_profile(user_id)

    async def update_preferences(
        self,
        user_id: uuid.UUID,
        theme: Optional[str] = None,
        timezone: Optional[str] = None,
        language: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        res = await self.db.execute(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        prefs = res.scalars().first()
        if not prefs:
            prefs = UserPreferences(user_id=user_id)
            self.db.add(prefs)
            await self.db.flush()

        if theme is not None:
            prefs.theme = theme
        if timezone is not None:
            prefs.timezone = timezone
        if language is not None:
            prefs.language = language
        if extra_data is not None:
            prefs.extra_data = extra_data

        await self.db.flush()
        return await self.get_profile(user_id)

    async def update_notification_preferences(
        self,
        user_id: uuid.UUID,
        email_enabled: Optional[bool] = None,
        push_enabled: Optional[bool] = None,
        sms_enabled: Optional[bool] = None,
        trade_alerts: Optional[bool] = None,
        price_alerts: Optional[bool] = None,
        news_alerts: Optional[bool] = None,
        system_alerts: Optional[bool] = None,
    ) -> Dict[str, Any]:
        res = await self.db.execute(
            select(NotificationPreferences).where(
                NotificationPreferences.user_id == user_id
            )
        )
        notif = res.scalars().first()
        if not notif:
            notif = NotificationPreferences(user_id=user_id)
            self.db.add(notif)
            await self.db.flush()

        if email_enabled is not None:
            notif.email_enabled = email_enabled
        if push_enabled is not None:
            notif.push_enabled = push_enabled
        if sms_enabled is not None:
            notif.sms_enabled = sms_enabled
        if trade_alerts is not None:
            notif.trade_alerts = trade_alerts
        if price_alerts is not None:
            notif.price_alerts = price_alerts
        if news_alerts is not None:
            notif.news_alerts = news_alerts
        if system_alerts is not None:
            notif.system_alerts = system_alerts

        await self.db.flush()
        return await self.get_profile(user_id)
