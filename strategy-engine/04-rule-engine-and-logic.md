# Strategy Builder & Execution Framework — Rule Engine & Logic

> Rule evaluation, logical operator nodes (AND, OR, NOT), nesting groups, and priorities.

---

## 1. Rule Parsing & Evaluation

The `RuleEngine` processes conditions in a DAG. It ensures parents (e.g. indicators) finish calculations before child decision nodes execute.

```
       [ RSI Crossing? ](True)     [ Close Above EMA? ](False)
                  │                           │
                  └─────────────┬─────────────┘
                                ▼
                       [ AND Logic Block ]
                                │
                                ▼ (False)
                       [ NOT Logic Block ]
                                │
                                ▼ (True)
                       [ Approved Signal ]
```

---

## 2. Supported Logical Operators

Traders build logical relationships using matching boolean operators:

- **AND**: Output is `True` only if all input connections evaluate to `True`.
- **OR**: Output is `True` if at least one input connection calculates to `True`.
- **NOT**: Inverts the incoming boolean signal (`True` becomes `False`).
- **Nested Groups**: Users can route decisions through nested sub-gates (e.g., `(Cond A AND Cond B) OR NOT Cond C`).
- **Priority Rules**: Evaluation orders run starting from low dependency chains up to final decision boxes.

---

## 3. Dynamic Strategy Inputs

Logical conditions can evaluate parameters across multiple domains:

- **Technical Indicators**: Price vs. EMA/RSI levels.
- **Pattern Recognition**: Candlestick patterns (e.g. Hammer, Doji).
- **Market Structure**: Breaks of Structure (BoS) or sweeps.
- **Support & Resistance**: FVG crossings, Order Blocks.
- **Volume & Open Interest**: Volume surges, OI accumulation.
- **Option Greeks**: Delta, Gamma, Theta limits.
- **Market Regime**: Active regime classifications (e.g. Range, Trend).
- **Risk Metrics**: Account drawdowns, current volatility.
- **News Sentiment**: Sentiment scores for target symbols.
- **Time & Session**: Expiry dates, market sessions (e.g. Pre-market, Intraday).
- **Portfolio State**: Used margins, free cash balances.
