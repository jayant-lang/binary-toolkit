"""
End-to-End Integration Tests for RT-API REST Endpoints
Tests full data flow: API request -> Database transaction -> Audit log.
"""

import pytest
from fastapi.testclient import TestClient
from run_server import app
from backend.database import SessionLocal
from backend.models import Quote, OutlierReview, AuditLog

client = TestClient(app)

def test_api_dashboard_summary():
    """Tests /api/v1/dashboard/summary endpoint."""
    response = client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert "headline_index" in data
    assert "automated_sourcing_pct" in data
    assert data["automated_sourcing_pct"] >= 95.0
    assert "traffic_coverage_pct" in data
    assert data["traffic_coverage_pct"] >= 90.0

def test_api_routes_inventory():
    """Tests /api/v1/routes returns monitored sectors."""
    response = client.get("/api/v1/routes")
    assert response.status_code == 200
    routes = response.json()
    assert len(routes) > 0
    del_bom = next((r for r in routes if r["route_id"] == "DEL-BOM-OUT"), None)
    assert del_bom is not None
    assert del_bom["origin_iata"] == "DEL"
    assert del_bom["dest_iata"] == "BOM"

def test_api_quotes_stream():
    """Tests /api/v1/quotes returns canonical schema."""
    response = client.get("/api/v1/quotes?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "quotes" in data
    assert len(data["quotes"]) > 0
    q = data["quotes"][0]
    assert "total_fare_inr" in q
    assert "advance_horizon" in q
    assert "qc_flags" in q

def test_fod_manual_quote_submission():
    """Tests submitting guided manual entry via FOD workbench."""
    payload = {
        "route_id": "DEL-BOM-OUT",
        "airline_code": "6E",
        "flight_no": "6E-9999",
        "cabin": "ECONOMY",
        "base_fare": 4800.0,
        "taxes_fees": 1120.0,
        "total_fare_inr": 5920.0,
        "officer_id": "FOD_TEST_OFFICER_01",
        "officer_station": "Mumbai Regional Office, NSO"
    }
    response = client.post("/api/v1/fod/entries", json=payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["status"] == "INGESTED"

    # Verify quote exists in DB
    db = SessionLocal()
    try:
        quote = db.query(Quote).filter(Quote.flight_no == "6E-9999").first()
        assert quote is not None
        assert quote.total_fare_inr == 5920.0
        assert quote.source_id == "FOD_MANUAL"

        # Verify audit log
        audit = db.query(AuditLog).filter(AuditLog.user_id == "FOD_TEST_OFFICER_01").first()
        assert audit is not None
    finally:
        db.close()

def test_cpi_monthly_csv_download():
    """Tests machine-readable monthly CPI feed generation."""
    response = client.get("/api/v1/cpi/monthly-feed?format=csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    content = response.text
    assert "Year_Month" in content
    assert "07.3.1" in content
