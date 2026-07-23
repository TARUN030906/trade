from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class RefreshRequest(BaseModel):
    refresh_token: str

class RequestPasswordResetRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=6)

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)

class ResendVerificationRequest(BaseModel):
    email: EmailStr

# Profile
class PreferenceSchema(BaseModel):
    theme: str = "dark"
    timezone: str = "Asia/Kolkata"
    language: str = "en"
    extra_data: Optional[Dict[str, Any]] = None

class NotificationPreferenceSchema(BaseModel):
    email_enabled: bool = True
    push_enabled: bool = True
    sms_enabled: bool = False
    trade_alerts: bool = True
    price_alerts: bool = True
    news_alerts: bool = False
    system_alerts: bool = True

class ProfileResponse(BaseModel):
    id: str
    username: str
    email: str
    display_name: str
    avatar_url: Optional[str] = None
    is_email_verified: bool
    language: str
    accessibility_options: Dict[str, Any]
    preferences: PreferenceSchema
    notification_preferences: NotificationPreferenceSchema

class ProfileUpdateRequest(BaseModel):
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    language: Optional[str] = None
    accessibility_options: Optional[Dict[str, Any]] = None

class PreferenceUpdateRequest(BaseModel):
    theme: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None
    extra_data: Optional[Dict[str, Any]] = None

# Sessions
class SessionResponseSchema(BaseModel):
    id: UUID
    token_prefix: str
    expires_at: datetime
    device_name: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    is_trusted: bool
    last_active_at: Optional[datetime] = None

# Workspaces
class WorkspaceCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    organization_id: UUID

class WorkspaceUpdateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)

class WorkspaceMemberAddRequest(BaseModel):
    user_id: UUID
    role: str = "member"

class WorkspaceMemberRoleUpdateRequest(BaseModel):
    role: str

class WorkspaceMemberResponseSchema(BaseModel):
    user_id: UUID
    username: str
    display_name: Optional[str] = None
    email: EmailStr
    role: str
    joined_at: str

# Organizations
class OrganizationCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None

class OrganizationInviteRequest(BaseModel):
    email: EmailStr
    role: str = "member"

class OrganizationInviteAcceptRequest(BaseModel):
    token: str

class OrganizationMemberResponseSchema(BaseModel):
    user_id: UUID
    username: str
    display_name: Optional[str] = None
    email: EmailStr
    role: str
    joined_at: str

# Roles & Permissions
class PermissionSchema(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    resource: Optional[str] = None
    action: Optional[str] = None

class RoleSchema(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    is_system: bool
