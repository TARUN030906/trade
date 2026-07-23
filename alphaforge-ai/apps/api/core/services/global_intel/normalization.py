from typing import Dict, Optional

class CurrencyNormalizationEngine:
    """
    Handles translation and conversion matrices for global asset currencies normalization.
    """
    def __init__(self, exchange_rates: Optional[Dict[str, float]] = None):
        # Default exchange rates relative to USD (1 USD = rate units of target currency)
        # e.g., INR = 83.0 (meaning 83 INR = 1 USD, so 1 INR = 1/83 USD = 0.012 USD)
        self.rates = exchange_rates or {
            "USD": 1.0,
            "INR": 83.0,
            "EUR": 0.92,
            "GBP": 0.79,
            "JPY": 155.0,
            "SGD": 1.35,
            "HKD": 7.8,
            "CNY": 7.2
        }

    def convert_amount(self, amount: float, from_curr: str, to_curr: str) -> float:
        """
        Converts financial value from one currency to another using the exchange rate matrix.
        """
        f_curr = from_curr.upper()
        t_curr = to_curr.upper()
        
        if f_curr == t_curr:
            return amount
            
        if f_curr not in self.rates or t_curr not in self.rates:
            # Fallback direct conversion if not found
            return amount
            
        # Convert to USD first
        amount_usd = amount / self.rates[f_curr]
        # Convert from USD to target
        return amount_usd * self.rates[t_curr]

    def normalize_price_series(self, prices: list[float], currency: str, target_base: str = "USD") -> list[float]:
        """
        Standardizes pricing series history to target currency base.
        """
        return [self.convert_amount(p, currency, target_base) for p in prices]
