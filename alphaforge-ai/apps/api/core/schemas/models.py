from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field

# Base UUID schema
class BaseSchema(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --- Foundation Schemas ---

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class UserResponse(BaseSchema, UserBase):
    is_active: bool
    version: int

class OrganizationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=255)

class OrganizationCreate(OrganizationBase):
    pass

class OrganizationResponse(BaseSchema, OrganizationBase):
    version: int

class WorkspaceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    organization_id: UUID

class WorkspaceCreate(WorkspaceBase):
    pass

class WorkspaceResponse(BaseSchema, WorkspaceBase):
    version: int

# --- Market Schemas ---

class InstrumentBase(BaseModel):
    symbol: str = Field(..., max_length=50)
    name: str = Field(..., max_length=255)
    exchange_id: UUID
    asset_class_id: UUID
    is_tradable: bool = True

class InstrumentCreate(InstrumentBase):
    pass

class InstrumentResponse(BaseSchema, InstrumentBase):
    pass

# --- Trading Schemas ---

class OrderBase(BaseModel):
    symbol: str
    side: str  # BUY, SELL
    type: str  # LIMIT, MARKET
    quantity: float = Field(..., gt=0)
    price: float = Field(..., ge=0)

class OrderCreate(OrderBase):
    account_id: UUID

class OrderResponse(BaseSchema, OrderBase):
    account_id: UUID
    status: str
    filled_quantity: float
