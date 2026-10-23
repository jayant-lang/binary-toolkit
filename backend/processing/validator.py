"""
Quality Control & Validation Engine
Implements PRD FR-2.4:
- Basic structural constraints (fare > 0, taxes <= total, base + taxes = total)
- Distance band plausibility checks
- Cross-source price discrepancy validation
"""

from typing import Dict, Any, List, Tuple
from backend.config import settings

class QuoteValidator:
    @staticmethod
    def validate_quote(quote: Dict[str, Any], distance_km: float = 1000.0) -> Tuple[bool, List[str]]:
        """
        Validates a single quote against statutory and statistical sanity rules.
        Returns (is_valid, list_of_flags).
        """
        flags = []

        base_fare = quote.get("base_fare", 0.0)
        taxes_fees = quote.get("taxes_fees", 0.0)
        total_fare = quote.get("total_fare_inr", 0.0)

        # Rule 1: Fare positivity & tax integrity
        if total_fare <= 0.0:
            flags.append("FLAG_NON_POSITIVE_FARE")
        if taxes_fees < 0.0:
            flags.append("FLAG_NEGATIVE_TAX")
        if taxes_fees > total_fare:
            flags.append("FLAG_TAX_EXCEEDS_TOTAL")
        if abs((base_fare + taxes_fees) - total_fare) > 1.0:
            flags.append("FLAG_FARE_SUM_MISMATCH")

        # Rule 2: Distance band plausibility bounds
        cabin = quote.get("cabin", "ECONOMY")
        if cabin == "BUSINESS":
            bounds = {"min": 5000.0, "max": 200000.0}
        elif distance_km < 500:
            bounds = settings.PRICE_BOUNDS["short"]
        elif distance_km <= 1500:
            bounds = settings.PRICE_BOUNDS["medium"]
        else:
            bounds = settings.PRICE_BOUNDS["long"]

        if total_fare < bounds["min"]:
            flags.append(f"FLAG_BELOW_MIN_BOUND_{int(bounds['min'])}")
        elif total_fare > bounds["max"]:
            flags.append(f"FLAG_ABOVE_MAX_BOUND_{int(bounds['max'])}")

        is_valid = len([f for f in flags if not f.startswith("FLAG_ABOVE") and not f.startswith("FLAG_BELOW")]) == 0
        return is_valid, flags

    @staticmethod
    def check_cross_source_tolerance(
        airline_quote: Dict[str, Any],
        ota_quote: Dict[str, Any]
    ) -> Tuple[bool, float]:
        """
        Validates whether identical itineraries between airline direct and OTA
        remain within acceptable tolerance (PRD: median discrepancy <= 2%).
        """
        price_air = airline_quote.get("total_fare_inr", 0.0)
        price_ota = ota_quote.get("total_fare_inr", 0.0)

        if price_air <= 0 or price_ota <= 0:
            return False, 100.0

        gap_pct = abs(price_air - price_ota) / price_air * 100.0
        is_acceptable = gap_pct <= settings.MAX_CROSS_SOURCE_DISCREPANCY_PCT
        return is_acceptable, round(gap_pct, 2)
