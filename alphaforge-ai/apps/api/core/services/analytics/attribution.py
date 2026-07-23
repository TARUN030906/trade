import numpy as np
from typing import Dict, Any, List

class AttributionEngine:
    @staticmethod
    def calculate_brinson_attribution(
        portfolio_weights: Dict[str, float],   # e.g. {"Technology": 0.4, "Finance": 0.6}
        benchmark_weights: Dict[str, float],   # e.g. {"Technology": 0.3, "Finance": 0.7}
        portfolio_returns: Dict[str, float],   # e.g. {"Technology": 0.12, "Finance": 0.08}
        benchmark_returns: Dict[str, float]    # e.g. {"Technology": 0.10, "Finance": 0.07}
    ) -> Dict[str, Any]:
        """
        Computes sector-level Allocation, Selection, and Interaction effects using the Brinson-Fachler model.
        
        Allocation Effect: (w_p - w_b) * (R_b - R_b_total)
        Selection Effect: w_b * (R_p - R_b)
        Interaction Effect: (w_p - w_b) * (R_p - R_b)
        Total Active Return segment: Allocation + Selection + Interaction
        """
        # Determine aggregate sectors list
        sectors = set(list(portfolio_weights.keys()) + list(benchmark_weights.keys()))
        
        # Calculate benchmark total returns (sum of weight * return)
        R_b_total = 0.0
        for s in sectors:
            w_b = benchmark_weights.get(s, 0.0)
            r_b = benchmark_returns.get(s, 0.0)
            R_b_total += w_b * r_b
            
        attribution_results = {}
        total_allocation = 0.0
        total_selection = 0.0
        total_interaction = 0.0
        
        for s in sectors:
            w_p = portfolio_weights.get(s, 0.0)
            w_b = benchmark_weights.get(s, 0.0)
            r_p = portfolio_returns.get(s, 0.0)
            r_b = benchmark_returns.get(s, 0.0)
            
            allocation = (w_p - w_b) * (r_b - R_b_total)
            selection = w_b * (r_p - r_b)
            interaction = (w_p - w_b) * (r_p - r_b)
            total_active = allocation + selection + interaction
            
            attribution_results[s] = {
                "portfolio_weight": w_p,
                "benchmark_weight": w_b,
                "portfolio_return": r_p,
                "benchmark_return": r_b,
                "allocation_effect": float(allocation),
                "selection_effect": float(selection),
                "interaction_effect": float(interaction),
                "total_effect": float(total_active)
            }
            
            total_allocation += allocation
            total_selection += selection
            total_interaction += interaction
            
        return {
            "sectors": attribution_results,
            "totals": {
                "allocation_effect": float(total_allocation),
                "selection_effect": float(total_selection),
                "interaction_effect": float(total_interaction),
                "total_active_return": float(total_allocation + total_selection + total_interaction)
            }
        }
