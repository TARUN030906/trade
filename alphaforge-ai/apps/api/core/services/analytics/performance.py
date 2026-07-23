import numpy as np
from typing import List, Dict, Any, Tuple
from datetime import datetime

class PerformanceEngine:
    @staticmethod
    def calculate_twr(subperiod_returns: List[float]) -> float:
        """
        Calculates Time-Weighted Return (TWR) by compounding sub-period returns.
        Formula: TWR = [(1 + R1) * (1 + R2) * ... * (1 + Rn)] - 1
        """
        if not subperiod_returns:
            return 0.0
        return float(np.prod([1.0 + r for r in subperiod_returns]) - 1.0)

    @staticmethod
    def calculate_mwr(
        initial_value: float,
        final_value: float,
        cash_flows: List[Tuple[float, float]], # list of (days_from_start, cash_flow_amount)
        total_days: int
    ) -> float:
        """
        Calculates Money-Weighted Return (MWR) using Internal Rate of Return (IRR) math.
        Finds 'r' such that: Final Value = Initial Value * (1+r) + Sum(CF_i * (1+r)^( (total_days - days_i)/total_days ))
        Returns the decimal rate. Simplified solver.
        """
        if total_days <= 0:
            return 0.0
            
        def NPV(rate: float) -> float:
            val = initial_value * (1.0 + rate)
            for days, cf in cash_flows:
                fraction = (total_days - days) / total_days
                val += cf * ((1.0 + rate) ** fraction)
            return val - final_value

        # simple Secant solver
        r0, r1 = 0.01, 0.10
        f0, f1 = NPV(r0), NPV(r1)
        for _ in range(100):
            if abs(f1 - f0) < 1e-12:
                break
            r_next = r1 - f1 * (r1 - r0) / (f1 - f0)
            r0, r1 = r1, r_next
            f0, f1 = f1, NPV(r_next)
            if abs(f1) < 1e-8:
                return float(r1)
                
        return float(r1)

    @staticmethod
    def calculate_rolling_returns(daily_returns: List[float], window_days: int) -> List[float]:
        """
        Calculates rolling compounded returns over continuous windows.
        """
        if len(daily_returns) < window_days:
            return []
        
        arr = np.array(daily_returns)
        rolling = []
        for i in range(len(arr) - window_days + 1):
            sub = arr[i:i+window_days]
            comp = np.prod(1.0 + sub) - 1.0
            rolling.append(float(comp))
        return rolling
