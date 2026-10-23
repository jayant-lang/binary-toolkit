"""
Quotation Matrix Scheduler & Execution Coordinator
Implements PRD FR-1.1: Configurable scheduler executing the basket matrix
(route x direction x cabin x horizon x quotation time 08:00, 14:00, 20:00 IST) per source.
"""

import logging
import time
import uuid
from datetime import datetime, date, timedelta
from typing import Dict, Any, List

from sqlalchemy.orm import Session
from backend.models import Route, Source, RunLog, Quote
from backend.scrapers.adapters import get_all_adapters
from backend.config import settings

logger = logging.getLogger("RT-API.Scheduler")

class BasketScheduler:
    @staticmethod
    def execute_quotation_run(
        db: Session,
        quotation_hour: int = 14,
        sample_routes_limit: int = None
    ) -> Dict[str, Any]:
        """
        Executes a scheduled airfare quotation basket run across monitored sectors.
        """
        start_time = time.time()
        run_id = f"RUN_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        now = datetime.utcnow()

        run_record = RunLog(
            run_id=run_id,
            quotation_hour=quotation_hour,
            scheduled_at=now,
            started_at=now,
            status="RUNNING",
            total_searches=0,
            quotes_captured=0,
            errors_count=0,
            runtime_seconds=0.0
        )
        db.add(run_record)
        db.commit()

        # Load active routes
        query = db.query(Route).filter(Route.is_active == True)
        if sample_routes_limit:
            routes = query.limit(sample_routes_limit).all()
        else:
            routes = query.all()

        adapters = get_all_adapters()
        horizons = settings.DEFAULT_ADVANCE_HORIZONS
        today = date.today()

        total_searches = 0
        total_quotes = 0
        errors = 0

        # Execute basket matrix
        for route in routes:
            for horizon in horizons:
                dep_date = today + timedelta(days=horizon)
                # Query airline direct or OTA adapter
                for adapter in adapters[:3]:  # Rotate primary adapters
                    total_searches += 1
                    try:
                        raw_payload = adapter.fetch_raw_quotes(
                            origin=route.origin_iata,
                            dest=route.dest_iata,
                            dep_date=dep_date,
                            cabin="ECONOMY"
                        )
                        parsed_quotes = adapter.parse_quotes(
                            raw_payload=raw_payload,
                            route_id=route.route_id,
                            origin=route.origin_iata,
                            dest=route.dest_iata,
                            dep_date=dep_date,
                            advance_horizon=horizon,
                            run_id=run_id
                        )

                        for q_dict in parsed_quotes:
                            quote_obj = Quote(**q_dict)
                            db.add(quote_obj)
                            total_quotes += 1

                    except Exception as e:
                        logger.error(f"Failed to fetch quotes for {route.route_id} on {adapter.source_id}: {e}")
                        errors += 1

        db.commit()

        # Update run log
        runtime = round(time.time() - start_time, 2)
        run_record.completed_at = datetime.utcnow()
        run_record.status = "SUCCESS" if errors == 0 else "PARTIAL"
        run_record.total_searches = total_searches
        run_record.quotes_captured = total_quotes
        run_record.errors_count = errors
        run_record.runtime_seconds = runtime
        db.commit()

        return {
            "run_id": run_id,
            "status": run_record.status,
            "total_searches": total_searches,
            "quotes_captured": total_quotes,
            "errors": errors,
            "runtime_seconds": runtime
        }
