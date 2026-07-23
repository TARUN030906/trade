import pytest
import numpy as np
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.core.services.derivatives.greeks import calculate_greeks
from apps.api.core.services.derivatives.iv import solve_iv, calculate_iv_rank, calculate_iv_percentile
from apps.api.core.services.derivatives.oi import classify_oi_buildup
from apps.api.core.services.derivatives.pcr import calculate_pcr, calculate_strike_wise_pcr
from apps.api.core.services.derivatives.max_pain import calculate_max_pain
from apps.api.core.services.derivatives.flow import evaluate_option_flow
from apps.api.core.services.derivatives.models import OptionChainItem, OptionContract, OptionType

client = TestClient(app)

def test_black_scholes_greeks():
    """Verify Delta signs, pricing and basic behavior of BS Greeks engine."""
    spot = 100.0
    strike = 100.0
    dte = 30.0
    iv = 0.20
    r = 0.05
    
    # 1. Call greeks
    call_greeks = calculate_greeks(spot, strike, dte, iv, r, "CALL")
    assert call_greeks["price"] > 0
    assert 0.0 < call_greeks["delta"] < 1.0
    assert call_greeks["gamma"] > 0
    assert call_greeks["vega"] > 0
    assert call_greeks["theta"] < 0
    
    # 2. Put greeks
    put_greeks = calculate_greeks(spot, strike, dte, iv, r, "PUT")
    assert put_greeks["price"] > 0
    assert -1.0 < put_greeks["delta"] < 0.0
    assert put_greeks["gamma"] == call_greeks["gamma"]  # Gamma is equal for calls/puts
    assert put_greeks["vega"] == call_greeks["vega"]    # Vega is equal for calls/puts

def test_implied_volatility_solver():
    """Verify Newton-Raphson & Bisection solvers recover target IV from a B-S price."""
    spot = 100.0
    strike = 105.0
    dte = 45.0
    target_iv = 0.25
    r = 0.05
    
    # Generate calls/puts BS prices
    greeks_call = calculate_greeks(spot, strike, dte, target_iv, r, "CALL")
    call_mkt_price = greeks_call["price"]
    
    # Solve call
    solved_call_iv = solve_iv(spot, strike, dte, call_mkt_price, r, "CALL")
    assert pytest.approx(solved_call_iv, abs=1e-2) == target_iv
    
    # Solve put
    greeks_put = calculate_greeks(spot, strike, dte, target_iv, r, "PUT")
    put_mkt_price = greeks_put["price"]
    solved_put_iv = solve_iv(spot, strike, dte, put_mkt_price, r, "PUT")
    assert pytest.approx(solved_put_iv, abs=1e-2) == target_iv

def test_iv_rank_and_percentile():
    history = [0.15, 0.20, 0.25, 0.30, 0.35]
    
    # Rank
    assert pytest.approx(calculate_iv_rank(0.20, history)) == 0.25
    assert calculate_iv_rank(0.15, history) == 0.0
    assert calculate_iv_rank(0.35, history) == 1.0
    
    # Percentile
    assert calculate_iv_percentile(0.22, history) == 0.4
    assert calculate_iv_percentile(0.36, history) == 1.0

def test_oi_buildup_classification():
    # Long Buildup: Price UP, OI UP
    assert classify_oi_buildup(10.0, 5000).value == "LONG_BUILDUP"
    # Short Buildup: Price DOWN, OI UP
    assert classify_oi_buildup(-5.0, 3000).value == "SHORT_BUILDUP"
    # Long Unwinding: Price DOWN, OI DOWN
    assert classify_oi_buildup(-3.0, -1000).value == "LONG_UNWINDING"
    # Short Covering: Price UP, OI DOWN
    assert classify_oi_buildup(4.0, -2500).value == "SHORT_COVERING"

def test_pcr_calculation():
    chain = [
        OptionChainItem(
            strike=100.0,
            call=OptionContract(strike=100.0, option_type=OptionType.CALL, open_interest=1000),
            put=OptionContract(strike=100.0, option_type=OptionType.PUT, open_interest=1500)
        ),
        OptionChainItem(
            strike=105.0,
            call=OptionContract(strike=105.0, option_type=OptionType.CALL, open_interest=2000),
            put=OptionContract(strike=105.0, option_type=OptionType.PUT, open_interest=500)
        )
    ]
    
    # Total call = 3000, Total put = 2000 => PCR = 2/3
    assert calculate_pcr(chain) == pytest.approx(0.666, abs=1e-3)
    
    strike_pcr = calculate_strike_wise_pcr(chain)
    assert strike_pcr[100.0] == 1.5
    assert strike_pcr[105.0] == 0.25

def test_max_pain():
    chain = [
        OptionChainItem(
            strike=95.0,
            call=OptionContract(strike=95.0, option_type=OptionType.CALL, open_interest=100),
            put=OptionContract(strike=95.0, option_type=OptionType.PUT, open_interest=500)
        ),
        OptionChainItem(
            strike=100.0,
            call=OptionContract(strike=100.0, option_type=OptionType.CALL, open_interest=1000),
            put=OptionContract(strike=100.0, option_type=OptionType.PUT, open_interest=1000)
        )
    ]
    # Max pain should yield 100
    assert calculate_max_pain(chain, 100.0) == 100.0

def test_flow_summary():
    chain = [
        OptionChainItem(
            strike=100.0,
            call=OptionContract(strike=100.0, option_type=OptionType.CALL, open_interest=1000, volume=15000), # Block trade & Unusual activity
            put=OptionContract(strike=100.0, option_type=OptionType.PUT, open_interest=5000, volume=1000)
        )
    ]
    summary = evaluate_option_flow(chain)
    assert summary.large_trade_volume == 15000
    assert summary.unusual_activity_count == 1

def test_fastapi_rest_endpoints():
    response = client.get("/derivatives/snapshot?instrument=NIFTY")
    assert response.status_code == 200
    data = response.json()
    assert data["instrument"] == "NIFTY"
    assert data["pcr_ratio"] > 0
    assert len(data["option_chain"]) > 0
    
    history_response = client.get("/derivatives/history?instrument=NIFTY")
    assert history_response.status_code == 200
    assert isinstance(history_response.json(), list)
