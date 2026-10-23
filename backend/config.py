"""
RT-API System Configuration
Implements PRD specifications for scheduling, weighting, thresholds, and storage.
"""

from pathlib import Path
from typing import List, Dict
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="allow")

    APP_NAME: str = "Real-Time Airfare Price Index for India (RT-API)"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False

    # Base Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    WORM_STORE_DIR: Path = DATA_DIR / "worm_store"
    EXPORTS_DIR: Path = DATA_DIR / "exports"

    # Database
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'rt_api.db'}"

    # Scraper & Ingestion Settings (FR-1)
    CRAWLER_USER_AGENT: str = "MoSPI-NSO-AirfareCrawler/1.0 (+https://mospi.gov.in/rt-api-crawler-policy; contact: price.stat-mospi@gov.in)"
    SCHEDULED_QUOTATION_HOURS_IST: List[int] = [8, 14, 20]  # 08:00, 14:00, 20:00 IST
    DEFAULT_ADVANCE_HORIZONS: List[int] = [7, 15, 30, 60]  # D+7, D+15, D+30, D+60
    DEFAULT_HORIZON_WEIGHTS: Dict[int, float] = {
        7: 0.35,
        15: 0.30,
        30: 0.25,
        60: 0.10
    }
    
    # Validation & Quality Control (FR-2)
    MAX_CROSS_SOURCE_DISCREPANCY_PCT: float = 2.0  # Median absolute gap <= 2%
    OUTLIER_Z_SCORE_THRESHOLD: float = 2.5        # Log-price z-scores > 2.5 flagged to human queue
    MAX_CARRY_FORWARD_DAYS: int = 2               # Carry-forward <= 2 days, then class-mean imputation

    # Plausibility Price Bounds by Distance Bands (INR)
    PRICE_BOUNDS: Dict[str, Dict[str, float]] = {
        "short": {"min": 1500.0, "max": 30000.0},     # < 500 km
        "medium": {"min": 2500.0, "max": 45000.0},    # 500 - 1500 km
        "long": {"min": 3500.0, "max": 65000.0},      # > 1500 km
        "international": {"min": 8000.0, "max": 180000.0}
    }

    # Index Base
    BASE_YEAR: int = 2024
    BASE_INDEX_VALUE: float = 100.0

settings = Settings()

# Ensure critical data directories exist
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.WORM_STORE_DIR.mkdir(parents=True, exist_ok=True)
settings.EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
