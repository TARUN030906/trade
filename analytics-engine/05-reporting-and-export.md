# Performance Analytics & Research Dashboard — Reporting & Export

> Analytics report builders, interval configurations (daily, weekly, monthly), and export document formats.

---

## 1. Automated Report Generation

The `ReportGenerator` schedules and compiles analytical research reports based on historical data.

```
       [ Trigger: Report Scheduler ]
                     │
                     ▼
       ┌──────────────────────────┐
       │ Ingest portfolio limits, │
       │ trades & risk metrics    │
       └─────────────┬────────────┘
                     ▼
       ┌──────────────────────────┐
       │   Compile Analytics:     │
       │- Sharpe, Sortino ratios  │
       │- Drawdown duration       │
       │- Win/Loss attribution    │
       │- AI accuracy calibration │
       └─────────────┬────────────┘
                     ▼
       [ Format Output Exporter ] ──► (Generates JSON, CSV, PDF)
```

### Report Schedules & Configurations
- **Daily Performance Report**: Compiles daily PnL, transaction charges, and active position metrics at EOD.
- **Weekly & Monthly Digests**: Breaks down returns attribution by asset sector, strategy performance, and risk metrics (e.g. VaR drift).
- **Quarterly Audits**: Aggregated summaries suitable for compliance logs and strategy reviews.

---

## 2. Export Engine Schemas

The export engine formats report datasets into download-ready files:

### 2.1 CSV Trades History Export Structure
Contains standardized columns for spreadsheet ingestion:
```csv
trade_id,portfolio_id,symbol,direction,entry_time,exit_time,entry_price,exit_price,quantity,realized_pnl,fees,regime
tr_10293,port_demo_01,RELIANCE,BUY,2026-07-18T10:00:00Z,2026-07-18T10:15:00Z,2400.0,2430.0,10.0,300.0,15.50,BULL_TREND
```

### 2.2 JSON Performance Summary Export Structure
```json
{
  "export_id": "exp_890234-23948",
  "portfolio_id": "port_demo_01",
  "generated_at": "2026-07-18T16:00:00Z",
  "performance_summary": {
    "net_return_pct": 14.25,
    "max_drawdown_pct": 4.12,
    "sharpe_ratio": 2.15,
    "win_rate": 0.58,
    "total_trades": 128
  }
}
```
---

## 3. Formatting Adapters

The engine supports exporters for:
- **CSV**: Text-based spreadsheet outputs.
- **Excel**: Multi-tab formatted documents.
- **JSON**: Raw structured data for API integrations.
- **PDF**: Pre-formatted research documents with equity curve charts (planned extension).
