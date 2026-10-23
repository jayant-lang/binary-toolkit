"""
Unit Tests for Data Validation & Log-Price Z-Score Outlier Detection
Implements PRD FR-2.4 & FR-2.5 validation verification.
"""

import math
import pytest
from backend.processing.validator import QuoteValidator
from backend.processing.deduplicator import ItineraryDeduplicator
from backend.processing.outlier_detector import OutlierDetector

def test_quote_validation_rules():
    """Tests basic statutory constraints and distance bounds."""
    # Valid quote
    valid_quote = {
        "base_fare": 4000.0,
        "taxes_fees": 1050.0,
        "total_fare_inr": 5050.0,
        "cabin": "ECONOMY"
    }
    is_valid, flags = QuoteValidator.validate_quote(valid_quote, distance_km=1148.0)
    assert is_valid is True
    assert len(flags) == 0

    # Negative total fare
    invalid_quote_1 = {
        "base_fare": -100.0,
        "taxes_fees": 500.0,
        "total_fare_inr": -100.0,
        "cabin": "ECONOMY"
    }
    is_valid_1, flags_1 = QuoteValidator.validate_quote(invalid_quote_1, distance_km=1000.0)
    assert is_valid_1 is False
    assert "FLAG_NON_POSITIVE_FARE" in flags_1

    # Taxes exceed total fare
    invalid_quote_2 = {
        "base_fare": 1000.0,
        "taxes_fees": 6000.0,
        "total_fare_inr": 5000.0,
        "cabin": "ECONOMY"
    }
    is_valid_2, flags_2 = QuoteValidator.validate_quote(invalid_quote_2, distance_km=1000.0)
    assert is_valid_2 is False
    assert "FLAG_TAX_EXCEEDS_TOTAL" in flags_2

def test_itinerary_deduplication():
    """Tests deduplication on matching key selecting lowest available fare."""
    quotes = [
        {
            "route_id": "DEL-BOM-OUT",
            "direction": "OUTBOUND",
            "flight_no": "6E-2041",
            "cabin": "ECONOMY",
            "fare_brand": "SAVER",
            "dep_date": "2026-09-20",
            "advance_horizon": 15,
            "total_fare_inr": 5400.0,
            "source_id": "MMT_OTA"
        },
        {
            "route_id": "DEL-BOM-OUT",
            "direction": "OUTBOUND",
            "flight_no": "6E-2041",
            "cabin": "ECONOMY",
            "fare_brand": "SAVER",
            "dep_date": "2026-09-20",
            "advance_horizon": 15,
            "total_fare_inr": 5200.0,  # Lower price on airline direct
            "source_id": "INDIGO_DIRECT"
        }
    ]
    deduped = ItineraryDeduplicator.deduplicate_quotes(quotes)
    assert len(deduped) == 1
    assert deduped[0]["total_fare_inr"] == 5200.0
    assert deduped[0]["source_id"] == "INDIGO_DIRECT"

def test_log_price_z_score_outlier_detection():
    """Tests log-price z-score calculation and threshold flagging."""
    # Standard prices around ~5,000 INR with one extreme spike (35,000 INR)
    normal_prices = [4800.0, 5000.0, 4950.0, 5100.0, 5050.0, 4900.0, 5150.0, 5000.0, 4950.0, 5050.0]
    spike_price = 35000.0
    all_prices = normal_prices + [spike_price]

    stats = OutlierDetector.calculate_log_price_z_scores(all_prices)
    # The last price should have z-score > 2.5
    last_z, cell_mean, std = stats[-1]
    assert last_z > 2.5
    assert cell_mean > 0
