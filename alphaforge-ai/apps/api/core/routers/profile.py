"""
Profile router — profile retrieval, avatar, preferences, notifications, and accessibility options updates.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.services.profile_service import ProfileService
from core.schemas.identity import (
    ProfileResponse, ProfileUpdateRequest, PreferenceUpdateRequest, NotificationPreferenceSchema
)

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=ProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    profile_service = ProfileService(db)
    profile = await profile_service.get_profile(current_user.id)
    return profile


@router.put("", response_model=ProfileResponse)
async def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    profile_service = ProfileService(db)
    profile = await profile_service.update_profile(
        user_id=current_user.id,
        display_name=payload.display_name,
        avatar_url=payload.avatar_url,
        language=payload.language,
        accessibility_options=payload.accessibility_options,
    )
    await db.commit()
    return profile


@router.put("/preferences", response_model=ProfileResponse)
async def update_preferences(
    payload: PreferenceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    profile_service = ProfileService(db)
    profile = await profile_service.update_preferences(
        user_id=current_user.id,
        theme=payload.theme,
        timezone=payload.timezone,
        language=payload.language,
        extra_data=payload.extra_data,
    )
    await db.commit()
    return profile


@router.put("/notifications", response_model=ProfileResponse)
async def update_notifications(
    payload: NotificationPreferenceSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    profile_service = ProfileService(db)
    profile = await profile_service.update_notification_preferences(
        user_id=current_user.id,
        email_enabled=payload.email_enabled,
        push_enabled=payload.push_enabled,
        sms_enabled=payload.sms_enabled,
        trade_alerts=payload.trade_alerts,
        price_alerts=payload.price_alerts,
        news_alerts=payload.news_alerts,
        system_alerts=payload.system_alerts,
    )
    await db.commit()
    return profile
