"""
SQLAlchemy Data Models
Implements the Canonical Quote Schema, Supporting Registry, and Historical Index Tables
specified in MoSPI/NSO RT-API PRD Section 9.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, Float, String, Boolean, DateTime, Date, ForeignKey, Index, Text
)
from sqlalchemy.orm import relationship
from backend.database import Base

class Route(Base):
    __tablename__ = "routes"

    route_id = Column(String(32), primary_key=True)  # e.g. "DEL-BOM-OUT"
    origin_iata = Column(String(3), nullable=False, index=True)
    dest_iata = Column(String(3), nullable=False, index=True)
    direction = Column(String(16), default="OUTBOUND")
    distance_km = Column(Float, nullable=False)
    category = Column(String(32), nullable=False)  # Metro-Metro, Metro-NonMetro, Regional/UDAN, International
    is_active = Column(Boolean, default=True)
    dgca_passenger_share = Column(Float, default=0.0)  # DGCA weight, e.g. 0.052

    quotes = relationship("Quote", back_populates="route")

class Source(Base):
    __tablename__ = "sources"

    source_id = Column(String(32), primary_key=True)  # e.g. "INDIGO_DIRECT", "MMT_OTA"
    name = Column(String(64), nullable=False)
    type = Column(String(32), nullable=False)  # airline_direct, ota, gds_api, fod_manual
    base_url = Column(String(256), nullable=False)
    rate_limit_rpm = Column(Integer, default=30)
    robots_allowed = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)

    quotes = relationship("Quote", back_populates="source")

class RunLog(Base):
    __tablename__ = "run_log"

    run_id = Column(String(64), primary_key=True)
    quotation_hour = Column(Integer, nullable=False)  # 8, 14, or 20
    scheduled_at = Column(DateTime, nullable=False)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(32), default="RUNNING")  # RUNNING, SUCCESS, PARTIAL, FAILED
    total_searches = Column(Integer, default=0)
    quotes_captured = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)
    runtime_seconds = Column(Float, default=0.0)

    quotes = relationship("Quote", back_populates="run")

class Quote(Base):
    __tablename__ = "quotes"

    quote_id = Column(String(64), primary_key=True)
    run_id = Column(String(64), ForeignKey("run_log.run_id"), nullable=False, index=True)
    source_id = Column(String(32), ForeignKey("sources.source_id"), nullable=False, index=True)
    route_id = Column(String(32), ForeignKey("routes.route_id"), nullable=False, index=True)

    origin_iata = Column(String(3), nullable=False)
    dest_iata = Column(String(3), nullable=False)
    direction = Column(String(16), default="OUTBOUND")
    dep_date = Column(Date, nullable=False, index=True)
    advance_horizon = Column(Integer, nullable=False, index=True)  # 7, 15, 30, 60
    dep_time_local = Column(String(8), default="10:00")
    airline_code = Column(String(4), nullable=False, index=True)  # 6E, AI, IX, SG, QP
    flight_no = Column(String(16), nullable=False)
    cabin = Column(String(16), default="ECONOMY", index=True)     # ECONOMY, BUSINESS
    fare_brand = Column(String(32), default="SAVER")
    currency = Column(String(3), default="INR")
    base_fare = Column(Float, nullable=False)
    taxes_fees = Column(Float, nullable=False)
    total_fare_inr = Column(Float, nullable=False, index=True)
    baggage_included_kg = Column(Float, default=15.0)
    refundable_flag = Column(Boolean, default=False)
    seats_left = Column(Integer, nullable=True)
    scraped_at_utc = Column(DateTime, default=datetime.utcnow, index=True)
    parse_confidence = Column(Float, default=1.0)
    qc_flags = Column(String(128), default="VALID")
    raw_payload_hash = Column(String(64), nullable=True)

    route = relationship("Route", back_populates="quotes")
    source = relationship("Source", back_populates="quotes")
    run = relationship("RunLog", back_populates="quotes")

    __table_args__ = (
        Index("idx_itinerary_match", "route_id", "direction", "flight_no", "cabin", "fare_brand", "dep_date", "advance_horizon"),
        Index("idx_quote_cell", "route_id", "cabin", "advance_horizon", "airline_code", "dep_date"),
    )

class OutlierReview(Base):
    __tablename__ = "outlier_queue"

    review_id = Column(Integer, primary_key=True, autoincrement=True)
    quote_id = Column(String(64), ForeignKey("quotes.quote_id"), nullable=False, unique=True)
    z_score = Column(Float, nullable=False)
    cell_mean = Column(Float, nullable=False)
    cell_std = Column(Float, nullable=False)
    flag_reason = Column(String(256), nullable=False)
    status = Column(String(32), default="PENDING")  # PENDING, APPROVED, REJECTED
    reviewed_by = Column(String(64), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DailyIndex(Base):
    __tablename__ = "index_daily"

    id = Column(Integer, primary_key=True, autoincrement=True)
    index_date = Column(Date, nullable=False, index=True)
    level = Column(String(32), nullable=False)  # elementary, route, category, national
    dimension_key = Column(String(64), nullable=False, index=True)
    cabin = Column(String(16), default="ECONOMY")
    jevons_index = Column(Float, nullable=False)
    laspeyres_index = Column(Float, nullable=False)
    sample_size = Column(Integer, default=0)
    imputed_flag = Column(String(32), default="NONE")  # NONE, CARRY_FORWARD, CLASS_MEAN
    vintage = Column(String(16), default="INITIAL")    # FLASH, INITIAL, FINAL

    __table_args__ = (
        Index("idx_daily_lookup", "index_date", "level", "dimension_key", "cabin"),
    )

class MonthlyIndex(Base):
    __tablename__ = "index_monthly"

    id = Column(Integer, primary_key=True, autoincrement=True)
    year_month = Column(String(7), nullable=False, unique=True, index=True)  # YYYY-MM
    item_code = Column(String(32), default="07.3.1")                         # Air Fare CPI code
    headline_index = Column(Float, nullable=False)                           # Economy all horizons
    business_index = Column(Float, nullable=False)
    base_fare_only_index = Column(Float, nullable=False)
    mom_change_pct = Column(Float, default=0.0)
    yoy_change_pct = Column(Float, default=0.0)
    vintage = Column(String(16), default="FINAL")
    status = Column(String(32), default="PUBLISHED")
    created_at = Column(DateTime, default=datetime.utcnow)

class WeightHistory(Base):
    __tablename__ = "weight_history"

    weight_id = Column(Integer, primary_key=True, autoincrement=True)
    effective_year = Column(Integer, nullable=False, index=True)
    route_id = Column(String(32), ForeignKey("routes.route_id"), nullable=False)
    airline_code = Column(String(4), nullable=False)
    traffic_weight = Column(Float, nullable=False)
    horizon_weight = Column(Float, nullable=False)
    source_reference = Column(String(128), default="DGCA Annual Civil Aviation Statistics")
    created_at = Column(DateTime, default=datetime.utcnow)

class FODManualEntry(Base):
    __tablename__ = "fod_manual_entries"

    entry_id = Column(String(64), primary_key=True)
    route_id = Column(String(32), ForeignKey("routes.route_id"), nullable=False)
    airline_code = Column(String(4), nullable=False)
    flight_no = Column(String(16), nullable=False)
    cabin = Column(String(16), default="ECONOMY")
    base_fare = Column(Float, nullable=False)
    taxes_fees = Column(Float, nullable=False)
    total_fare_inr = Column(Float, nullable=False)
    quote_date = Column(Date, nullable=False)
    officer_id = Column(String(64), nullable=False)
    officer_station = Column(String(64), nullable=False)
    verified_flag = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_log"

    log_id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(String(64), nullable=False)
    action = Column(String(64), nullable=False)  # OUTLIER_REVIEW, WEIGHT_UPDATE, MANUAL_QUOTE_ENTRY, RUN_TRIGGER
    entity_type = Column(String(32), nullable=False)
    entity_id = Column(String(64), nullable=False)
    before_state = Column(Text, nullable=True)
    after_state = Column(Text, nullable=True)
