import numpy as np
import pandas as pd
from typing import Dict, Any, List

class CrossAssetAnalyticsEngine:
    @staticmethod
    def calculate_correlation_matrix(asset_price_series: Dict[str, List[float]]) -> Dict[str, Dict[str, float]]:
        """
        Computes Pearson correlation matrix for multiple asset price series logs.
        All pricing histories must align by size (or truncate to minimal common set).
        """
        if not asset_price_series or len(asset_price_series) < 2:
            return {}
            
        min_len = min(len(v) for v in asset_price_series.values())
        if min_len < 2:
            return {}
            
        series_trimmed = {k: v[:min_len] for k, v in asset_price_series.items()}
        df = pd.DataFrame(series_trimmed)
        
        # Calculate percent daily return returns
        df_rets = df.pct_change().dropna()
        if len(df_rets) < 2:
            # Fallback to prices correlation if returns are too short
            df_rets = df
            
        corr_matrix = df_rets.corr(method="pearson").fillna(0.0)
        
        # Format as nested dictionary mapping
        results = {}
        for col_x in corr_matrix.columns:
            results[col_x] = {}
            for col_y in corr_matrix.columns:
                results[col_x][col_y] = float(corr_matrix.loc[col_x, col_y])
                
        return results

    @staticmethod
    def calculate_sector_rotation(sector_indices: Dict[str, List[float]]) -> Dict[str, float]:
        """
        Computes relative momentum index strength for identifying hot sectors.
        Score = (Closing Price / 30-day Simple Moving Average) - 1
        """
        scores = {}
        for sector, prices in sector_indices.items():
            if len(prices) < 30:
                # Fallback if history is short
                scores[sector] = 0.0
                continue
            curr_p = prices[-1]
            sma = np.mean(prices[-30:])
            scores[sector] = float((curr_p - sma) / sma if sma != 0 else 0)
        return scores

    @staticmethod
    def calculate_cross_asset_volatility(prices: List[float], lookback: int = 20) -> float:
        """
        Annualized rolling standard deviation of daily returns.
        """
        if len(prices) < lookback:
            return 0.0
        pct = pd.Series(prices).pct_change().dropna()
        if len(pct) == 0:
            return 0.0
        std = np.std(pct.iloc[-lookback:], ddof=1)
        return float(std * np.sqrt(252))
