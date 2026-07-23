import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock
import sys
import os
import uuid
from datetime import datetime, timezone

# Add api directory to import paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

# Set TESTING environment variable before importing main/app to bypass CSRF checks
os.environ["TESTING"] = "true"

from core.cache.base import cache_manager

# Mock Redis client returned by cache_manager.get_client()
mock_redis = AsyncMock()
mock_redis.ping.return_value = True
mock_redis.get.return_value = None
mock_redis.set.return_value = True
mock_redis.publish.return_value = 1
cache_manager.get_client = MagicMock(return_value=mock_redis)

from main import app, get_redis_client
from database import get_db_session
from core.routers.identity import get_current_user
from core.models.foundation import User
from core.models.billing import (
    PlatformPlan,
    BillingSubscription,
    PlatformLicense,
    PlatformSeatAllocation,
    UsageMeter,
    Invoice,
    PaymentTransition,
    Coupon,
    EntitlementSnapshot
)

# Mocked User instance
mock_org_id = uuid.uuid4()
mock_user = User(
    id=uuid.uuid4(),
    username="testtrader",
    email="trader@alphaforge.ai",
    display_name="Enterprise Trader",
    is_active=True,
    is_deleted=False,
    is_email_verified=True,
)
mock_user.role = "superadmin"

# Dependency mock overrides
async def mock_get_current_user():
    return mock_user

async def mock_db_session():
    db = AsyncMock()
    
    # Mock PlatformPlan return list
    mock_plan = PlatformPlan(
        id=uuid.uuid4(),
        name="Professional Team",
        code="professional",
        pricing={"monthly": 99, "annual": 990},
        features=["market_data", "reports", "ai_features"],
        quotas={"api_calls_limit": 100000}
    )
    mock_plan.created_at = datetime.now(timezone.utc)
    mock_plan.updated_at = datetime.now(timezone.utc)

    # Mock BillingSubscription return list
    mock_sub = BillingSubscription(
        id=uuid.uuid4(),
        user_id=mock_user.id,
        organization_id=None,
        plan_code="professional",
        status="monthly",
        current_period_start=datetime.now(timezone.utc),
        current_period_end=datetime.now(timezone.utc),
        cancel_at_period_end=False,
        stripe_subscription_id="sub_12345",
        stripe_customer_id="cus_12345",
        trial_start=None,
        trial_end=None
    )
    mock_sub.created_at = datetime.now(timezone.utc)
    mock_sub.updated_at = datetime.now(timezone.utc)

    # Mock License
    mock_lic = PlatformLicense(
        id=uuid.uuid4(),
        subscription_id=mock_sub.id,
        license_type="single_user",
        max_seats=5,
        is_active=True,
        license_key="AF-MOCKKEY-12345"
    )
    mock_lic.created_at = datetime.now(timezone.utc)

    # Mock UsageMeter
    mock_usage = UsageMeter(
        id=uuid.uuid4(),
        user_id=mock_user.id,
        organization_id=None,
        entity_type="api_calls",
        quantity=38290,
        recorded_at=datetime.now(timezone.utc)
    )
    mock_usage.created_at = datetime.now(timezone.utc)

    # Mock Invoice
    mock_invoice = Invoice(
        id=uuid.uuid4(),
        subscription_id=mock_sub.id,
        invoice_number="INV-2026-0032",
        amount=99.00,
        currency="USD",
        status="paid",
        payment_method="card",
        billing_details={},
        pdf_url="https://alphaforge.ai/mock/receipt"
    )
    mock_invoice.created_at = datetime.now(timezone.utc)

    # Mock Payment
    mock_payment = PaymentTransition(
        id=uuid.uuid4(),
        invoice_id=mock_invoice.id,
        payment_gateway_ref="ch_12345",
        amount=99.0,
        currency="USD",
        method="card",
        status="succeeded"
    )
    mock_payment.created_at = datetime.now(timezone.utc)

    # Mock EntitlementSnapshot
    mock_ent_snapshot = EntitlementSnapshot(
        id=uuid.uuid4(),
        user_id=mock_user.id,
        organization_id=None,
        subscription_id=mock_sub.id,
        active_plan="professional",
        license_type="single_user",
        seat_allocation=5,
        enabled_features=["market_data", "reports", "ai_features"],
        usage_quotas={"api_calls_limit": 100000},
        current_usage={"api_calls": 38290},
        billing_status="monthly",
        trial_status="not_trialing",
        expiration_date=datetime.now(timezone.utc),
        last_payment_status="paid"
    )
    mock_ent_snapshot.created_at = datetime.now(timezone.utc)

    # Mock execute sequences
    class MockResult:
        def __init__(self, items):
            self.items = items
        def scalars(self):
            class MockScalars:
                def __init__(self, scalar_items):
                    self.scalar_items = scalar_items
                def all(self):
                    return self.scalar_items
                def first(self):
                    return self.scalar_items[0] if self.scalar_items else None
            return MockScalars(self.items)
        def all(self):
            # Support .all() returning rows
            class MockRow:
                def __init__(self, rkeys):
                    self.rkeys = rkeys
                def __getitem__(self, idx):
                    return self.rkeys[idx]
            return [MockRow(["api_calls", 38290])]
        def scalar(self):
            if not self.items:
                return 0
            if isinstance(self.items[0], (float, int)):
                return self.items[0]
            return 1

    async def mock_execute(stmt):
        stmt_str = str(stmt).lower()
        if "platform_plans" in stmt_str:
            return MockResult([mock_plan])
        elif "platform_subscriptions" in stmt_str:
            return MockResult([mock_sub])
        elif "platform_licenses" in stmt_str:
            return MockResult([mock_lic])
        elif "platform_usage_meters" in stmt_str:
            if "sum" in stmt_str or "count" in stmt_str:
                return MockResult([38290])
            return MockResult([mock_usage])
        elif "platform_invoices" in stmt_str:
            return MockResult([mock_invoice])
        elif "platform_payments" in stmt_str:
            if "sum" in stmt_str:
                return MockResult([99.0])
            return MockResult([mock_payment])
        elif "platform_entitlement_snapshots" in stmt_str:
            return MockResult([mock_ent_snapshot])
        elif "users" in stmt_str:
            return MockResult([mock_user])
        return MockResult([])

    db.execute = mock_execute
    yield db

async def mock_redis_client():
    client = AsyncMock()
    client.ping.return_value = True
    client.get.return_value = None
    client.set.return_value = True
    client.publish.return_value = 1
    yield client

app.dependency_overrides[get_current_user] = mock_get_current_user
app.dependency_overrides[get_db_session] = mock_db_session
app.dependency_overrides[get_redis_client] = mock_redis_client

client = TestClient(app)

def test_list_plans():
    response = client.get("/billing/plans")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["code"] == "professional"

def test_create_plan():
    payload = {
        "name": "Team Premium",
        "code": "team",
        "pricing": {"monthly": 299},
        "features": ["market_data"],
        "quotas": {"api_calls_limit": 500000}
    }
    response = client.post("/billing/plans", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == "team"

def test_initiate_subscription():
    payload = {
        "plan_code": "professional",
        "trial_days": 14
    }
    response = client.post("/billing/subscriptions/initiate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["plan_code"] == "professional"
    assert data["status"] == "trial"

def test_renew_subscription():
    response = client.post(f"/billing/subscriptions/{uuid.uuid4()}/renew")
    assert response.status_code == 200
    data = response.json()
    assert data["plan_code"] == "professional"

def test_check_feature_authorization():
    response = client.get("/billing/entitlements/check?feature=market_data")
    assert response.status_code == 200
    data = response.json()
    assert data["authorized"] is True

def test_get_entitlement_snapshot():
    response = client.get("/billing/entitlements/snapshot")
    assert response.status_code == 200
    data = response.json()
    assert data["active_plan"] == "professional"
    assert "usage_quotas" in data
    assert "current_usage" in data

def test_record_usage_metric():
    payload = {
        "entity_type": "api_calls",
        "quantity": 100
    }
    response = client.post("/billing/usage/record", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["entity_type"] == "api_calls"

def test_list_invoices():
    response = client.get(f"/billing/invoices?subscription_id={uuid.uuid4()}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["invoice_number"] == "INV-2026-0032"

def test_capture_payment():
    payload = {
        "invoice_id": str(uuid.uuid4()),
        "amount": 99.0,
        "gateway_ref": "ch_mock_9999",
        "method": "card"
    }
    response = client.post("/billing/payments", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "succeeded"

def test_billing_metric_analytics():
    response = client.get("/billing/analytics")
    assert response.status_code == 200
    data = response.json()
    assert "mrr" in data
    assert "arr" in data
    assert "seat_utilization" in data

def test_payment_gateway_webhook():
    payload = {
        "type": "charge.succeeded",
        "data": {}
    }
    response = client.post("/billing/webhook", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "event_processed"
    assert data["event"] == "charge.succeeded"
