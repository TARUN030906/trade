# API Platform & Gateway — Testing Strategy

> Pytest API Gateway routing unit tests, Webhooks retry engine validation, and adding future API endpoints.

---

## 1. Automated Integration & Testing

The API Gateway reverse proxy routing rules, JWT signature checking, and the Webhooks retry pipeline are verified using our pytest suite.

### 1.1 Gateway Service Router Verification

```python
import pytest
from unittest.mock import Mock, patch
from src.rest.router import APIRouter

def test_api_gateway_path_proxy_routing():
    """
    Given an incoming REST request for '/api/v1/market/ticker'
    When validated and processed by the APIRouter
    Then the router must forward the payload to the internal Market Data Service.
    """
    router = APIRouter()
    
    # Configure mock gateway request
    mock_request = Mock()
    mock_request.path = "/api/v1/market/ticker"
    mock_request.method = "GET"
    mock_request.headers = {"Authorization": "Bearer valid_jwt_token_01"}
    
    with patch("src.rest.router.http_client.get") as mock_get:
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"status": "success", "data": "ticks"}
        
        response = router.route_request(mock_request)
        
        # Verify internal service target was called
        assert response["status"] == "success"
        mock_get.assert_called_once_with("http://market-service:8080/ticker", headers=mock_request.headers)
```

### 1.2 Webhooks Retries & Fallbacks Verification

```python
import pytest
from src.webhooks.webhooks_engine import WebhookDeliveryManager

def test_webhook_delivery_failure_retry_queuing():
    """
    Given an outbound webhook delivery configuration
    When the user HTTP POST endpoint returns a 503 Service Unavailable status
    Then the WebhookDeliveryManager must transition the task to a retry queue with backoff parameters.
    """
    manager = WebhookDeliveryManager()
    
    mock_webhook = {
        "url": "https://user-app.com/webhook-receiver",
        "secret": "signing_secret_key",
        "event_payload": {"event": "alert.triggered", "id": "alt_01"}
    }
    
    with patch("src.webhooks.webhooks_engine.http_client.post") as mock_post:
        # Mock connection failure code
        mock_post.return_value.status_code = 503
        
        # Ingress delivery attempt
        delivery_status, attempt = manager.dispatch_webhook(mock_webhook)
        
        # Verify first attempt failed and is queued back for retry
        assert delivery_status == "QUEUED_FOR_RETRY"
        assert attempt["retry_count"] == 1
        assert attempt["next_delivery_delay_sec"] == 10  # Initial 10s cooldown
```

---

## 2. Platform Extensibility

To extend calculations to a new external provider or adding a new REST endpoint:
1. **Map Gateway Paths**: Register proxy variables inside `config/routes.json`.
2. **Define API Model Interface**: Create JSON/Protobuf files inside `registry/schemas/` to keep contract specifications synchronized with auto-generated client SDKs.
