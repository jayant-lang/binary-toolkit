"""
Robust Outlier Detection Engine
Implements PRD FR-2.5:
Computes log-price z-scores per elementary cell (route x cabin x horizon)
and routes suspect quotes to human-review queue without silent auto-deletion.
"""

import math
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from backend.models import Quote, OutlierReview
from backend.config import settings

class OutlierDetector:
    @staticmethod
    def calculate_log_price_z_scores(
        prices: List[float]
    ) -> List[Tuple[float, float, float]]:
        """
        Calculates log-transformed price z-scores:
        y = ln(p)
        z = (y - mean(y)) / std(y)
        Returns list of (z_score, cell_mean_price, cell_std_price).
        """
        n = len(prices)
        if n < 4:
            # Insufficient sample for statistical outlier detection
            return [(0.0, sum(prices) / max(n, 1), 0.0) for _ in prices]

        log_prices = [math.log(p) for p in prices]
        mean_log = sum(log_prices) / n
        var_log = sum((lp - mean_log) ** 2 for lp in log_prices) / (n - 1)
        std_log = math.sqrt(var_log)

        if std_log < 1e-6:
            return [(0.0, math.exp(mean_log), 0.0) for _ in prices]

        results = []
        for lp in log_prices:
            z = (lp - mean_log) / std_log
            results.append((round(z, 3), round(math.exp(mean_log), 2), round(std_log, 4)))

        return results

    @staticmethod
    def scan_and_enqueue_outliers(db: Session, quotes: List[Quote]) -> int:
        """
        Groups quotes by elementary cell (route_id, cabin, advance_horizon),
        computes log-price z-scores, and creates OutlierReview records for any |z| > 2.5.
        """
        cells: Dict[str, List[Quote]] = {}
        for q in quotes:
            cell_key = f"{q.route_id}|{q.cabin}|{q.advance_horizon}"
            if cell_key not in cells:
                cells[cell_key] = []
            cells[cell_key].append(q)

        outliers_flagged = 0
        threshold = settings.OUTLIER_Z_SCORE_THRESHOLD

        for cell_key, cell_quotes in cells.items():
            if len(cell_quotes) < 4:
                continue

            prices = [q.total_fare_inr for q in cell_quotes]
            stats = OutlierDetector.calculate_log_price_z_scores(prices)

            for quote, (z, mean_p, std_log) in zip(cell_quotes, stats):
                if abs(z) >= threshold:
                    # Check if already enqueued
                    existing = db.query(OutlierReview).filter(OutlierReview.quote_id == quote.quote_id).first()
                    if not existing:
                        reason = (
                            f"Log-price z-score {z:+.2f} exceeds threshold +-2.5. "
                            f"Quote fare: Rs.{quote.total_fare_inr:,.0f} vs cell geometric mean: Rs.{mean_p:,.0f}."
                        )
                        review_item = OutlierReview(
                            quote_id=quote.quote_id,
                            z_score=z,
                            cell_mean=mean_p,
                            cell_std=std_log,
                            flag_reason=reason,
                            status="PENDING"
                        )
                        db.add(review_item)
                        quote.qc_flags = f"OUTLIER_FLAGGED (z={z})"
                        outliers_flagged += 1

        if outliers_flagged > 0:
            db.commit()

        return outliers_flagged
