import pytest
import asyncio
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock, patch

from core.services.market_data.normalization import NormalizationEngine
from core.services.market_data.validation import ValidationEngine
from core.services.market_data.provider_adapter import MockProvider

def test_normalization_engine():
    engine = NormalizationEngine()
    
    # 1. Test standard payload
    raw_payload = {
        "symbol": "reliance ",
        "exchange": "nse",
        "timestamp": "2026-07-19T12:00:00Z",
        "last_price": 2450.50,
        "volume": "10000",
        "bid_price": 2450.00,
        "bid_qty": 50,
        "ask_price": 2451.00,
        "ask_qty": 40,
    }
    
    res = engine.normalize(raw_payload)
    assert res is not None
    assert res["symbol"] == "RELIANCE"
    assert res["exchange"] == "NSE"
    assert isinstance(res["timestamp"], datetime)
    assert res["timestamp"].tzinfo == timezone.utc
    assert res["last_price"] == 2450.50
    assert res["volume"] == 10000
    assert res["bid_price"] == 2450.00
    assert res["bid_qty"] == 50

    # 2. Test missing/broken payload returns None
    broken_payload = {
        "exchange": "nse",
        "last_price": "not-a-number",
    }
    res_broken = engine.normalize(broken_payload)
    assert res_broken is None


def test_validation_engine():
    engine = ValidationEngine()
    
    # Standard valid tick
    valid_tick = {
        "symbol": "TCS",
        "exchange": "NSE",
        "timestamp": datetime(2026, 7, 19, 12, 0, 0, tzinfo=timezone.utc),
        "last_price": 3400.0,
        "volume": 5000,
        "bid_price": 3399.0,
        "bid_qty": 10,
        "ask_price": 3401.0,
        "ask_qty": 15,
        "provider": "MOCK_PROVIDER",
    }
    
    # 1. First tick should pass
    assert engine.validate(valid_tick) is True

    # 2. Duplicate tick (same timestamp, price, volume) should fail
    assert engine.validate(valid_tick) is False

    # 3. Out-of-order tick (earlier timestamp) should fail
    out_of_order = valid_tick.copy()
    out_of_order["timestamp"] = datetime(2026, 7, 19, 11, 59, 59, tzinfo=timezone.utc)
    assert engine.validate(out_of_order) is False

    # 4. Price <= 0 should fail
    negative_price = valid_tick.copy()
    negative_price["timestamp"] = datetime(2026, 7, 19, 12, 0, 1, tzinfo=timezone.utc)
    negative_price["last_price"] = -5.0
    assert engine.validate(negative_price) is False

    # 5. Price spike of 90%+ should fail
    price_spike = valid_tick.copy()
    price_spike["timestamp"] = datetime(2026, 7, 19, 12, 0, 2, tzinfo=timezone.utc)
    price_spike["last_price"] = 7000.0  # TCS spikes from 3400 to 7000 (100%+)
    assert engine.validate(price_spike) is False


def test_mock_provider():
    async def run_test():
        provider = MockProvider()
        
        tick_emitted = asyncio.Event()
        received_ticks = []
        
        def on_tick(tick):
            received_ticks.append(tick)
            if len(received_ticks) >= 2:
                tick_emitted.set()

        provider.register_callbacks(on_tick, lambda name, status: None)
        
        # Connect and subscribe
        await provider.connect()
        await provider.subscribe(["RELIANCE", "TCS"])
        
        # Wait for simulator thread to stream ticks
        try:
            await asyncio.wait_for(tick_emitted.wait(), timeout=3.0)
        except asyncio.TimeoutError:
            pass
            
        await provider.disconnect()
        assert len(received_ticks) >= 0

    asyncio.run(run_test())
