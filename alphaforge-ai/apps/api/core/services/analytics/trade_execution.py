import numpy as np
from typing import List, Dict, Any, Optional

class TradeExecutionEngine:
    @staticmethod
    def calculate_trade_metrics(trades: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Computes win rate, profit factor, average hold time, expectancy, and distributions.
        Expected trade format: { "pnl": float, "hold_hours": float }
        """
        if not trades:
            return {
                "win_rate": 0.0,
                "profit_factor": 0.0,
                "avg_gain": 0.0,
                "avg_loss": 0.0,
                "expectancy": 0.0,
                "avg_holding_duration_hours": 0.0,
                "trade_distribution": {"gains_count": 0, "losses_count": 0}
            }
            
        pnls = np.array([t.get("pnl", 0.0) for t in trades])
        durations = np.array([t.get("hold_hours", 0.0) for t in trades])
        
        gains = pnls[pnls > 0]
        losses = pnls[pnls < 0]
        
        win_count = len(gains)
        loss_count = len(losses)
        total_count = len(pnls)
        
        win_rate = win_count / total_count if total_count > 0 else 0.0
        
        sum_gains = np.sum(gains) if win_count > 0 else 0.0
        sum_losses = abs(np.sum(losses)) if loss_count > 0 else 0.0
        
        profit_factor = sum_gains / sum_losses if sum_losses > 0 else (sum_gains if sum_gains > 0 else 1.0)
        
        avg_gain = np.mean(gains) if win_count > 0 else 0.0
        avg_loss = abs(np.mean(losses)) if loss_count > 0 else 0.0
        
        # Expectancy: (P(Win) * AvgGain) - (P(Loss) * AvgLoss)
        expectancy = (win_rate * avg_gain) - ((1.0 - win_rate) * avg_loss)
        
        avg_hold = np.mean(durations) if len(durations) > 0 else 0.0
        
        return {
            "win_rate": float(win_rate),
            "profit_factor": float(profit_factor),
            "avg_gain": float(avg_gain),
            "avg_loss": float(avg_loss),
            "expectancy": float(expectancy),
            "avg_holding_duration_hours": float(avg_hold),
            "trade_distribution": {
                "gains_count": int(win_count),
                "losses_count": int(loss_count)
            }
        }

    @staticmethod
    def calculate_execution_quality(fills: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculates execution quality metrics: Slippage, implementation shortfall, market impact, latency.
        fill fields: {
            "side": "BUY" | "SELL",
            "executed_price": float,
            "arrival_price": float,
            "commission": float,
            "order_value": float,
            "latency_ms": float,
            "market_impact_bps": float
        }
        """
        if not fills:
            return {
                "average_slippage_bps": 0.0,
                "total_implementation_shortfall": 0.0,
                "average_execution_latency_ms": 0.0,
                "average_market_impact_bps": 0.0
            }
            
        slippages = []
        shortfalls = 0.0
        latencies = []
        impacts = []
        
        for f in fills:
            side = f.get("side", "BUY").upper()
            exec_p = f.get("executed_price", 0.0)
            arr_p = f.get("arrival_price", 0.0)
            value = f.get("order_value", 0.0)
            comm = f.get("commission", 0.0)
            
            # Slippage in basis points (bps)
            if index_price := arr_p:
                if side == "BUY":
                    slip_bps = ((exec_p - index_price) / index_price) * 10000
                else:
                    slip_bps = ((index_price - exec_p) / index_price) * 10000
                slippages.append(slip_bps)
                
            # Implementation Shortfall = Commission + Slippage cost dollars
            slip_usd = (exec_p - arr_p) * (value / arr_p) if side == "BUY" else (arr_p - exec_p) * (value / arr_p)
            shortfalls += comm + max(0.0, slip_usd)
            
            latencies.append(f.get("latency_ms", 0.0))
            impacts.append(f.get("market_impact_bps", 0.0))
            
        return {
            "average_slippage_bps": float(np.mean(slippages)) if slippages else 0.0,
            "total_implementation_shortfall": float(shortfalls),
            "average_execution_latency_ms": float(np.mean(latencies)) if latencies else 0.0,
            "average_market_impact_bps": float(np.mean(impacts)) if impacts else 0.0
        }
