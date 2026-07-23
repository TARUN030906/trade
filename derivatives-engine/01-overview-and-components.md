# Options & Derivatives Intelligence Platform — Overview & Components

> Institutional-grade derivatives analytics and intelligence platform. Processes real-time options streams, computes Greeks, tracking open interest builds, volatility surfaces and option flows.

---

## 1. Derivatives Intelligence Pipeline

Rather than simply formatting options tables for retail visualization, the engine feeds real-time feeds into independent analyzer engines. These components generate structured flags that feed directly into the Decision Support Engine:

```
                            [ Option Tick / LTP Stream ]
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │  Option Chain Service  │
                            │ (Calls, Puts, Strikes) │
                            └────────────┬───────────┘
                                         │
        ┌──────────────┬───────────────┬─┴─────────────┬──────────────┬──────────────┐
        ▼              ▼               ▼               ▼              ▼              ▼
  ┌──────────┐   ┌──────────┐    ┌──────────┐    ┌──────────┐   ┌──────────┐   ┌──────────┐
  │  Greeks  │   │OI Engine │    │IV Engine │    │PCR Engine│   │Max Pain  │   │Option    │
  │  Engine  │   │(Buildups)│    │(Surfaces)│    │ (Trends) │   │ (Strikes)│   │ Flow     │
  └────┬─────┘   └────┬─────┘    └────┬─────┘    └────┬─────┘   └────┬─────┘   └────┬─────┘
       │              │               │               │              │              │
       └──────────────┼───────────────┼───────────────┼──────────────┴──────────────┘
                      ▼               ▼               ▼
                      ┌───────────────────────────────┐
                      │    Derivatives Intelligence   │
                      │  (Consolidators & Analytics)  │
                      └───────────────┬───────────────┘
                                      │ In-Memory Matrix Payload
                                      ▼
                      ┌───────────────────────────────┐
                      │        Evidence Engine        │
                      └───────────────────────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-derivatives-engine/
├── config/                          # Configuration parameters
│   ├── settings.py                  # Black-Scholes limits, yield curves
│   └── strikes_rules.json           # Strike range, volume thresholds
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App initialization
│   │
│   ├── chain/                       # Option Chain parser
│   │   ├── __init__.py
│   │   └── chain_service.py         # Option chain builder
│   │
│   ├── engines/                     # Specialized math analyzers
│   │   ├── __init__.py
│   │   ├── greeks.py                # Black-Scholes analytics
│   │   ├── open_interest.py         # Long/Short buildups
│   │   ├── implied_vol.py           # IV percentiles, smiles
│   │   ├── max_pain.py              # Strike pain calculations
│   │   └── flow.py                  # Sweep / Block flow alerts
│   │
│   ├── intelligence/                # Intelligence consolidator
│   │   ├── __init__.py
│   │   └── aggregator.py            # Generates sentiment metrics
│   │
│   └── queue/                       # Event Bus handlers
│       ├── subscriber.py            # Receives raw option feeds
│       └── publisher.py             # Publishes Greeks, OI alerts
│
└── tests/
    ├── test_greeks.py
    └── test_max_pain.py
```

---

## 3. Core Component Execution Flow

1. **Option Tick Processing**: Option contract volumes and open interest updates are received from the market subscriber.
2. **Execute Math Engines**: Compute implied volatility and Greeks (Delta, Gamma, Theta, Vega) in parallel.
3. **Analyze Volume Flows & OI**: Track intraday Put-Call Ratios, Max Pain levels, and block trade activities.
4. **Compile Derivatives intelligence**: Aggregate metrics to evaluate market sentiment bias, expiry pressure points, and liquidity zones.
5. **Publish Evidence**: Dispatched to the central `Market Event Bus` to feed the risk manager, AI Assistant, and chart panels.
