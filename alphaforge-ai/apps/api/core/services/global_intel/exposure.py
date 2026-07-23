from typing import Dict, List, Any

# Note we import from global_intel now
from core.services.global_intel.normalization import CurrencyNormalizationEngine

class GlobalExposureEngine:
    """
    Computes geographical, asset-class, sector, and currency exposures across multi-asset portfolios.
    """
    @staticmethod
    def calculate_regional_exposure(
        asset_weights: Dict[str, float], # e.g. {"AAPL": 0.40, "RELIANCE": 0.60}
        asset_regions: Dict[str, str]    # e.g. {"AAPL": "Americas", "RELIANCE": "Asia"}
    ) -> Dict[str, float]:
        """
        Groups allocated asset weights by geographic region.
        """
        exposures = {}
        for asset, weight in asset_weights.items():
            reg = asset_regions.get(asset, "Other")
            exposures[reg] = exposures.get(reg, 0.0) + weight
            
        # Normalize sum to match target weights total
        return {k: float(v) for k, v in exposures.items()}

    @staticmethod
    def calculate_currency_exposure(
        assets_value: Dict[str, float],        # Absolute holdings, e.g. {"AAPL": 150000.0, "RELIANCE": 830000.0}
        assets_currency: Dict[str, str],     # Base asset currency, e.g. {"AAPL": "USD", "RELIANCE": "INR"}
        target_base: str = "USD",
        normalization_engine: CurrencyNormalizationEngine = None
    ) -> Dict[str, Any]:
        """
        Aggregates assets market values by local currency, normalizing totals to target base currency.
        """
        norm = normalization_engine or CurrencyNormalizationEngine()
        
        exposures_base = {}
        total_value_base = 0.0
        
        # Group and normalize values
        for asset, val in assets_value.items():
            curr = assets_currency.get(asset, "USD").upper()
            val_base = norm.convert_amount(val, curr, target_base)
            
            exposures_base[curr] = exposures_base.get(curr, 0.0) + val_base
            total_value_base += val_base
            
        # Compute percentages
        exposures_pct = {}
        for curr, val_base in exposures_base.items():
            exposures_pct[curr] = val_base / total_value_base if total_value_base > 0 else 0.0
            
        return {
            "total_value_base": float(total_value_base),
            "currency_distribution_base": {k: float(v) for k, v in exposures_base.items()},
            "currency_distribution_pct": {k: float(v) for k, v in exposures_pct.items()}
        }
