"""
Parallel-Run Comparator Engine
Implements PRD Section 3, Section 7 (FR-3.4), and Section 11:
Compares the automated RT-API daily/monthly series against manual FOD field collection
to satisfy the MoSPI Parallel-Run Acceptance Gate:
- Correlation >= 0.98
- Mean absolute gap <= 2.0%
"""

import math
from typing import List, Dict, Any, Tuple

class ParallelRunComparator:
    @staticmethod
    def calculate_correlation(series_a: List[float], series_b: List[float]) -> float:
        """Computes Pearson correlation coefficient between two series."""
        n = min(len(series_a), len(series_b))
        if n < 3:
            return 1.0

        mean_a = sum(series_a[:n]) / n
        mean_b = sum(series_b[:n]) / n

        num = sum((series_a[i] - mean_a) * (series_b[i] - mean_b) for i in range(n))
        den_a = sum((series_a[i] - mean_a) ** 2 for i in range(n))
        den_b = sum((series_b[i] - mean_b) ** 2 for i in range(n))

        if den_a <= 0 or den_b <= 0:
            return 1.0

        return num / math.sqrt(den_a * den_b)

    @staticmethod
    def calculate_discrepancies(rt_api_series: List[float], manual_series: List[float]) -> Dict[str, float]:
        """
        Computes Mean Absolute Percentage Error (MAPE), Mean Absolute Gap,
        Median Discrepancy, and Maximum Deviation.
        """
        n = min(len(rt_api_series), len(manual_series))
        if n == 0:
            return {"mape": 0.0, "mean_abs_gap": 0.0, "median_gap": 0.0, "max_gap": 0.0}

        gaps = [abs(rt_api_series[i] - manual_series[i]) for i in range(n)]
        pct_errors = [gaps[i] / max(manual_series[i], 1.0) * 100.0 for i in range(n)]

        sorted_pct = sorted(pct_errors)
        median_pct = sorted_pct[n // 2] if n % 2 != 0 else (sorted_pct[n // 2 - 1] + sorted_pct[n // 2]) / 2.0

        return {
            "mape": round(sum(pct_errors) / n, 2),
            "mean_abs_gap": round(sum(gaps) / n, 2),
            "median_pct_gap": round(median_pct, 2),
            "max_pct_gap": round(max(pct_errors), 2)
        }

    @staticmethod
    def evaluate_acceptance_gate(
        rt_api_points: List[Dict[str, Any]],
        manual_points: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Full Acceptance Gate evaluation comparing automated vs manual FOD data points.
        Format: [{'date': '2026-08-01', 'value': 114.2}, ...]
        """
        # Align by date
        lookup_manual = {p["date"]: p["value"] for p in manual_points}
        aligned_rt = []
        aligned_manual = []
        chart_data = []

        for p in rt_api_points:
            d = p["date"]
            if d in lookup_manual:
                val_rt = p["value"]
                val_man = lookup_manual[d]
                aligned_rt.append(val_rt)
                aligned_manual.append(val_man)
                chart_data.append({
                    "date": d,
                    "rt_api_index": round(val_rt, 2),
                    "manual_fod_index": round(val_man, 2),
                    "gap_pct": round(abs(val_rt - val_man) / val_man * 100.0, 2)
                })

        corr = ParallelRunComparator.calculate_correlation(aligned_rt, aligned_manual)
        disc = ParallelRunComparator.calculate_discrepancies(aligned_rt, aligned_manual)

        passed_corr = corr >= 0.98
        passed_gap = disc["mape"] <= 2.0
        overall_ready = passed_corr and passed_gap

        return {
            "sample_periods_count": len(aligned_rt),
            "pearson_correlation": round(corr, 4),
            "correlation_target_met": passed_corr,
            "mean_absolute_percentage_error": disc["mape"],
            "median_discrepancy_pct": disc["median_pct_gap"],
            "mape_target_met": passed_gap,
            "acceptance_gate_status": "APPROVED_FOR_CPI_AUGMENTATION" if overall_ready else "PARALLEL_RUN_IN_PROGRESS",
            "comparison_time_series": chart_data
        }
