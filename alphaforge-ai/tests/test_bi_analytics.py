import os
os.environ["TESTING"] = "true"

import pytest
import time
from fastapi.testclient import TestClient

from apps.api.main import app
from core.services.analytics.kpis import KPIEngine
from core.services.analytics.engine import analytics_engine
from core.services.analytics.reports import report_manager
from core.services.analytics.exports import export_manager

client = TestClient(app)

def test_kpi_calculations():
    # Setup mock trades
    trades = [
        {"pnl": 1000.0},
        {"pnl": -500.0},
        {"pnl": 2000.0},
        {"pnl": -200.0}
    ]
    kpi = KPIEngine.calculate_portfolio_kpis(trades, 10000.0, 12300.0)
    assert kpi["total_trades"] == 4
    assert kpi["net_profit"] == 2300.0
    assert kpi["win_rate"] == 0.5
    assert kpi["profit_factor"] == 3000.0 / 700.0
    assert kpi["max_drawdown_pct"] < 0.10

    # Risk KPIs
    rk = KPIEngine.calculate_risk_kpis([0.02, 0.04, 0.06], leverage=2.0, margin_usage=0.45)
    assert rk["leverage_ratio"] == 2.0
    assert rk["limits_violated_count"] == 0
    assert rk["overall_risk_level"] == "MODERATE"


    # Strategy KPIs
    st = KPIEngine.calculate_strategy_kpis([
        {"params_optimized": True, "monte_carlo_pass_rate": 0.9, "historic_win_rate": 0.55},
        {"params_optimized": False, "monte_carlo_pass_rate": 0.6, "historic_win_rate": 0.45}
    ])
    assert st["total_active_strategies"] == 2
    assert st["optimized_strategies_pct"] == 0.5
    assert st["monte_carlo_pass_pct"] == 0.5

@pytest.mark.asyncio
async def test_analytics_snapshot_aggregation():
    pkg = await analytics_engine.compute_and_persist_snapshot(
        workspace_id="test_ws",
        snapshot_type="EXECUTIVE",
        time_range="30d"
    )
    
    assert pkg.workspace_id == "test_ws"
    assert "sharpe_ratio" in pkg.portfolio_kpis
    assert "overall_risk_level" in pkg.risk_kpis
    assert pkg.calculation_metadata is not None

def test_report_generation_and_exports():
    # Force mock cached snapshot load fallback
    rpt = report_manager.generate_report("test_ws", "performance", "30d")
    assert rpt["report_type"] == "PERFORMANCE"
    assert len(rpt["sections"]) > 0
    assert rpt["kpis"]["sharpe_ratio"] > 0
    
    # Export JSON
    json_out = export_manager.export_to_json(rpt)
    assert "sections" in json_out
    
    # Export CSV
    csv_out = export_manager.export_to_csv(rpt["kpis"])
    assert "sharpe_ratio" in csv_out
    
    # Export Markdown
    md_out = export_manager.export_to_markdown(rpt)
    assert "# " in md_out
    
    # Export Excel & PDF
    assert len(export_manager.export_to_excel_mock(rpt)) > 0
    assert len(export_manager.export_to_pdf_mock(rpt)) > 0

def test_analytics_api_endpoints():
    payload = {
        "workspace_id": "api_test_workspace",
        "snapshot_type": "EXECUTIVE",
        "time_range": "30d"
    }
    
    # 1. Compute
    resp = client.post("/analytics/snapshot/compute", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["workspace_id"] == "api_test_workspace"
    
    # 2. Latest
    resp_l = client.get("/analytics/snapshot/latest?workspace_id=api_test_workspace")
    assert resp_l.status_code == 200
    assert resp_l.json()["workspace_id"] == "api_test_workspace"

    # 3. Segmented KPIs
    resp_k = client.get("/analytics/kpis?workspace_id=api_test_workspace")
    assert resp_k.status_code == 200
    k_data = resp_k.json()
    assert "portfolio" in k_data
    assert "risk" in k_data

    # 4. Generate report
    resp_r = client.get("/analytics/reports/generate?workspace_id=api_test_workspace&report_type=performance")
    assert resp_r.status_code == 200
    assert resp_r.json()["report_type"] == "PERFORMANCE"

    # 5. Export reports formats
    for fmt in ["json", "csv", "markdown", "excel", "pdf"]:
        resp_e = client.get(f"/analytics/reports/export?workspace_id=api_test_workspace&report_type=performance&export_format={fmt}")
        assert resp_e.status_code == 200
        assert len(resp_e.content) > 0

    # 6. Save User custom layout grids configurations
    dash_payload = {
        "user_id": "test_user_id_bi",
        "name": "My Custom Analytics Dashboard",
        "dashboard_type": "EXECUTIVE",
        "layout_grid": {"w1": {"x": 0, "y": 0, "w": 6, "h": 4}},
        "widgets": [{"id": "w1", "name": "Watchlist", "widget_type": "watchlist"}]
    }
    resp_d_save = client.post("/analytics/dashboards", json=dash_payload)
    assert resp_d_save.status_code == 200
    
    # 7. Get layout
    resp_d_get = client.get("/analytics/dashboards?user_id=test_user_id_bi")
    assert resp_d_get.status_code == 200
    d_list = resp_d_get.json()
    assert len(d_list) == 1
    assert d_list[0]["name"] == "My Custom Analytics Dashboard"
