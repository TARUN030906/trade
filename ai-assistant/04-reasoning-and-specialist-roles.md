# AI Research Assistant — Specialist Roles & Reasoning

> Orchestrator routing loops, prompt specializing structures, and AI safety criteria rules.

---

## 1. Specialist AI Analyst Roles

Rather than using a single generic persona, the platform routes queries to specialized analysis roles. This modular approach improves response consistency and bounds LLM context:

```
                            [ User Enriched Query ]
                                       │
                                       ▼
                       [ Intent Detector Router Loop ]
                                       │
         ┌──────────────────┬──────────┴───────┬──────────────────┐
         ▼                  ▼                  ▼                  ▼
  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
  │Market Analyst│   │ Port Analyst │   │ Risk Analyst │   │ Coach/Guide  │
  │ (Trends/TA)  │   │  (PnL/NAV)   │   │ (Metrics/VaR)│   │(Strategies)  │
  └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
```

- **Market Analyst**: Evaluates trend directions, support/resistance zones, and indicators.
- **Portfolio Analyst**: Reviews portfolio allocations, returns timelines, and cash usage.
- **Risk Analyst**: Explains stress testing scenarios and tail-risk metrics.
- **Strategy Coach**: Helps users build strategies in the Strategy Builder workspace.
- **Research Assistant**: Summarizes reports, news feeds, and historical backtests.
- **Platform Guide**: Assists users with platform navigation and documentation.

---

## 2. Prompt Orchestration & Routing Loop

1. **Classify Intent**: Parse the user's question to determine the required role (e.g. "Why is my drawdown increasing?" maps to the `Risk Analyst` role).
2. **Select System Prompt Template**: Retrieve the matching system prompt config (e.g., loading the `Risk Analyst` prompt which instructs the model to prioritize margin limits and tail risk evidence).
3. **Format Context and Instructions**: Combine the system prompt, current workspace context, and retrieved evidence into the LLM context window.
4. **Generate Answer**: The selected specialist role processes the query and generates the response.

---

## 3. AI Safety & Guardrails Enforcement

To ensure institutional compliance and protect users, the safety engine enforces strict response constraints:

- **Strict Trading Disclaimer**: The system must never execute trades or provide financial advice. It must explicitly state that outputs are for research and informational purposes only:
  > **Safety Note**: This analysis is for educational and research purposes only. AlphaForge AI does not execute trades or guarantee financial outcomes.
- **Confidence Calibration Warning**: The assistant must explicitly state uncertainty when input data is incomplete or conflicting (e.g. "News is bearish, but volume indicates strong support; overall confidence is low").
- **Unverifiable Claims Suppression**: Flags and removes assertions that are not backed by retrieved evidence (e.g., claiming a stock will rise by $10\%$ tomorrow).
