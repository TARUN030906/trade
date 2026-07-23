# Financial News Intelligence Engine — Entity & Instrument Mapping

> Named Entity Recognition (NER), financial classification rules, and company ticker mapping.

---

## 1. Named Entity Recognition (NER) Pipeline

Standard language libraries are too generic for financial terminology. The engine uses a custom **NER Entity Extractor** framework to parse relevant financial players and metadata.

```
 Headline: "Infosys CEO Salil Parekh announces USD 500M expansion in Germany"
                                │
                                ▼
                   [ Named Entity Extraction ]
           ┌────────────────────┴────────────────────┐
           ▼                                         ▼
   Entities Detected                         Classification
   - "Infosys"                               - Company
   - "Salil Parekh"                          - Executive
   - "USD 500M"                              - Financial Metric
   - "Germany"                               - Region (DE)
```

- **Extraction Entities classification**:
  - **Company Names**: Extracted matches checked against exchange registries.
  - **Index Names**: NIFTY, SENSEX, BANKNIFTY.
  - **Commodities**: Gold, Crude Oil, Natural Gas.
  - **Currencies**: INR, USD, EUR, GBP.
  - **Government Agencies**: SEBI, RBI, SEC, Fed.
  - **Executives**: CEO, CFO, Board members.

---

## 2. Dynamic Instrument Mapper (`InstrumentMapper`)

Once entities are extracted, the `InstrumentMapper` resolves them to database trading tickers and sectors:

```
                          Entity: "Reliance"
                                │
                                ▼
                     ┌──────────────────┐
                     │ InstrumentMapper │
                     └────────┬─────────┘
                              ├─► Check ISIN database
                              ├─► Check Sector: ENERGY
                              ├─► Check Theme: Conglomerate
                              │
            ┌─────────────────┴─────────────────┐
            ▼                                   ▼
   Stock: RELIANCE.NS                 Sector: Oil & gas
   Futures: RELIANCE26JUL             Theme: Green Energy
```

- **Matching Logic**:
  - Checks if the extracted company name contains known trade names.
  - Returns the unique ISIN and primary exchange ticker (e.g. `RELIANCE.NS`).
  - Matches futures/options instruments belonging to the parent stock contract.

---

## 3. Article Classification Matrix

The engine categorizes articles into 16 distinct categories using a fast classifier layer:

| Group ID | Topic Name | Keyword Anchors | Primary Sector Impacted |
|---|---|---|---|
| `EARN` | Earnings | EPS, Earnings, revenue, net profit, EBITDA | Specific Company |
| `CORP` | Corporate Action | Dividend, bonus share, stock split, buyback | Specific Company |
| `REG` | Regulation | SEBI investigation, compliance audit, FCC | Sectors / Markets |
| `ECON` | Economy | GDP, industrial production, PMI indices | Entire Markets |
| `INFLD` | Inflation | CPI, WPI inflation levels, price indexes | Bond/Equity Markets |
| `POL` | Central Bank Policy | Repo rates, Fed interest hikes, dot plot | Banking / Real Estate |
| `GEO` | Geopolitics | Tariff wars, trade embargo, Suez shipping | Comm / Metals / Oil |
| `MNA` | Mergers & Acquisitions | Acquisition, takeover target, merger value | Involved Companies |
