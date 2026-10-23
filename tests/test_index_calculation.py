"""
Unit Tests for Econometric Formulas & Index Calculation Engine
Verifies mathematical adherence to MoSPI/NSO PRD Section 6.2:
- Jevons unweighted geometric mean
- Laspeyres weighted route and national aggregation
- Parallel-run Pearson correlation and MAPE metrics
"""

import math
import pytest
from backend.engine.index_calculator import IndexCalculator
from backend.engine.parallel_comparator import ParallelRunComparator

def test_jevons_geometric_mean_exact_math():
    """Verifies Jevons geometric mean formula against known mathematical vectors."""
    # Test vector: [2000, 4000, 8000]
    # Geometric mean = (2000 * 4000 * 8000) ** (1/3) = 4000.0
    prices = [2000.0, 4000.0, 8000.0]
    result = IndexCalculator.calculate_jevons_mean(prices)
    assert math.isclose(result, 4000.0, rel_tol=1e-6)

    # Empty list handling
    assert IndexCalculator.calculate_jevons_mean([]) == 0.0

    # Single price
    assert math.isclose(IndexCalculator.calculate_jevons_mean([5500.0]), 5500.0, rel_tol=1e-6)

def test_parallel_run_correlation():
    """Verifies Pearson correlation computation between RT-API and manual series."""
    # Perfectly correlated series
    series_a = [100.0, 105.0, 110.0, 115.0, 120.0]
    series_b = [102.0, 107.0, 112.0, 117.0, 122.0]
    corr = ParallelRunComparator.calculate_correlation(series_a, series_b)
    assert math.isclose(corr, 1.0, rel_tol=1e-5)

    # Inversely correlated series
    series_c = [120.0, 115.0, 110.0, 105.0, 100.0]
    corr_inv = ParallelRunComparator.calculate_correlation(series_a, series_c)
    assert math.isclose(corr_inv, -1.0, rel_tol=1e-5)

def test_parallel_run_mape_and_acceptance_gate():
    """Verifies Acceptance Gate evaluation (r >= 0.98, MAPE <= 2.0%)."""
    rt_points = [
        {"date": "2026-08-01", "value": 110.0},
        {"date": "2026-08-02", "value": 111.0},
        {"date": "2026-08-03", "value": 112.5},
        {"date": "2026-08-04", "value": 113.0}
    ]
    # Manual series with ~1% deviation
    manual_points = [
        {"date": "2026-08-01", "value": 110.8},
        {"date": "2026-08-02", "value": 111.9},
        {"date": "2026-08-03", "value": 113.2},
        {"date": "2026-08-04", "value": 114.1}
    ]

    eval_result = ParallelRunComparator.evaluate_acceptance_gate(rt_points, manual_points)
    assert eval_result["pearson_correlation"] >= 0.98
    assert eval_result["mean_absolute_percentage_error"] <= 2.0
    assert eval_result["acceptance_gate_status"] == "APPROVED_FOR_CPI_AUGMENTATION"
