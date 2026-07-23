# Paper Trading & Exchange Simulation Engine — Execution & Slippage

> Mathematical slippage models, market depth volume constraints, execution latency parameters, and bid/ask spread matching logic.

---

## 1. Bid/Ask Order Matching Logic

Rather than assuming instant fills at the last traded price (LTP), the `ExecutionEngine` simulates order fills against bid/ask spreads to replicate real market conditions:

$$P_{exec} = \begin{cases} 
Ask + \text{Slippage} & \text{for } \text{BUY } \text{orders} \\ 
Bid - \text{Slippage} & \text{for } \text{SELL } \text{orders} 
\end{cases}$$

- **Market Depth Matching**: Large orders are split across multiple depth bands. If the requested size exceeds the volume available at the top-of-book (L1), the execution spills over to L2 and L3 price levels, raising the average entry cost.

---

## 2. Quantitative Slippage Formulation

Slippage ($S$) is computed using a combination of volatility, bid-ask spread, and order size relative to market volume:

$$S = \left( \frac{Ask - Bid}{2} \right) + \sigma_{1m} \cdot \left( \frac{Q_{order}}{V_{1m}} \right)^{0.5} \cdot K_{market\_impact}$$

### Parameter Definitions
- **Spread Delta ($\frac{Ask - Bid}{2}$)**: Bps size of bid-ask friction.
- **Volatility ($\sigma_{1m}$)**: Standard deviation of log changes over the last 1 minute.
- **Participation Rate ($\frac{Q_{order}}{V_{1m}}$)**: Ratio of requested order size ($Q_{order}$) to average 1-minute historical volume ($V_{1m}$).
- **Market Impact Constant ($K_{market\_impact}$)**: Scaling factor (default = $0.15$ for highly liquid equities, $0.45$ for lower liquidity options/mini futures).

---

## 3. Execution Latency Emulation

To simulate broker API processing and network routing overhead, the engine delays executing orders using an asynchronous sleep timer:

$$\text{Latency}_{delay} = \text{BaseLatency}_{broker} + \text{Exponential}(\lambda) \quad (\text{in ms})$$

- **Standard delay**: Average $\lambda = 20$ms to $150$ms.
- **High-負荷 Queue Delay**: If system queue depth exceeds 2,500 operations, the delay increases linearly to match typical network congestion.
- **Fill Outcome**: While an order is delayed in the queue, underlying prices can move. The fill price is determined *after* the delay expires, allowing for realistic slippage and execution outcomes.
