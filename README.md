# Real-Time Airfare Price Index for India (RT-API)
**Ministry of Statistics & Programme Implementation (MoSPI) | National Statistical Office (NSO) — Price Statistics Division**

> Automated Web Scraping of Airline & Online Travel Aggregator Portals for Augmentation of the Consumer Price Index (CPI)

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com)
[![Statutory Standard](https://img.shields.io/badge/MoSPI-PRD%20v1.0-orange.svg)](#)
[![Compliance](https://img.shields.io/badge/DPDP%20Act%202023-Compliant-green.svg)](#)
[![Parallel-Run Gate](https://img.shields.io/badge/Acceptance%20Gate-r%20%E2%89%A5%200.98%20%7C%20MAPE%20%E2%89%A4%202%25-brightgreen.svg)](#)

---

## 1. Executive Overview

The **Real-Time Airfare Price Index for India (RT-API)** replaces low-frequency, narrow manual price collection with an automated, high-frequency data pipeline that collects airfares multiple times daily across domestic and international sectors. It compiles daily and monthly price indices adhering to international CPI compilation standards (ILO/IMF CPI Manual) and official DGCA traffic-based weighting matrices.

### Core Capabilities
1. **Automated Multi-Source Acquisition**: Pluggable adapters for domestic carriers (IndiGo, Air India, Air India Express, SpiceJet, Akasa) and Online Travel Aggregators (MakeMyTrip, Cleartrip, EaseMyTrip, Yatra, ixigo).
2. **Compliance-First Crawler Engine**: Full adherence to `robots.txt`, token-bucket rate limiting, identified institutional User-Agent header, and strict non-circumvention of CAPTCHAs (diverts to fallback hierarchy).
3. **Canonical Quote Normalization**: Extracts base fares, statutory airport taxes (UDF, PSF, ASF) and GST, baggage allowances, and refundability into an immutable WORM repository with cryptographic SHA-256 hashes.
4. **Log-Price Outlier Triage**: Flags observations with log-price $|z| > 2.5$ into an interactive review queue for Price Statistics Division statisticians, preventing silent auto-deletion of legitimate market shocks.
5. **Jevons & Laspeyres Econometric Engine**: Computes unweighted geometric elementary indices (Jevons formula) and Laspeyres route/national aggregations weighted by advance booking horizons (D+7, D+15, D+30, D+60) and DGCA passenger shares.
6. **Parallel-Run Comparator**: Continuous evaluation against Field Operations Division (FOD) ground truth to verify Pearson correlation $r \ge 0.98$ and $MAPE \le 2.0\%$.
7. **Institutional Web Portal & API**: MoSPI branded executive dashboard, route explorer, FOD manual entry workbench, and machine-readable monthly CPI feeds (CSV, JSON, SDMX-ML).

---

## 2. Directory Architecture

```
BINARY/
├── backend/
│   ├── config.py                 # Pydantic settings, thresholds, distance bounds
│   ├── database.py               # SQLite WAL mode / PostgreSQL engine setup
│   ├── models.py                 # Canonical Quote Schema & relational tables
│   ├── seed_data.py              # DGCA routes, airline shares & 90-day time series
│   ├── api/
│   │   └── router.py             # REST API endpoints & machine-readable exports
│   ├── scrapers/
│   │   ├── base.py               # BaseSourceAdapter, WORM storage, rate limiter
│   │   ├── adapters.py           # Airline Direct & OTA adapters
│   │   └── scheduler.py          # Quotation basket matrix execution manager
│   ├── processing/
│   │   ├── validator.py          # Distance bounds, taxes <= total, sanity checks
│   │   ├── deduplicator.py       # Itinerary matching & lowest fare selection
│   │   └── outlier_detector.py   # Log-price z-score calculation
│   └── engine/
│       ├── index_calculator.py   # Jevons elementary & Laspeyres national indices
│       └── parallel_comparator.py# Pearson correlation & MAPE validation engine
├── frontend/
│   ├── index.html                # MoSPI executive web portal with 7 tab modules
│   ├── styles.css                # Responsive Government design system (down to 390px)
│   ├── app.js                    # Canvas charting, API consumer, outlier modal logic
│   ├── methodology.html          # Official statistical methodology specification
│   ├── privacy.html              # DPDP Act 2023 statutory privacy policy
│   ├── terms.html                # Open Government Data License (OGDL-India)
│   ├── 404.html                  # Branded error page
│   ├── robots.txt                # Crawler policy & sitemap declaration
│   ├── sitemap.xml               # Search engine index mapping
│   └── favicon.svg               # Vector civil aviation statistical emblem
├── tests/
│   ├── test_index_calculation.py # Mathematical proofs for Jevons and Laspeyres
│   ├── test_validation_and_outliers.py # Boundary rules and outlier detection
│   └── test_api_and_pipeline.py  # End-to-end integration tests
├── data/
│   └── worm_store/               # Write-Once-Read-Many raw quote payload archive
├── run_server.py                 # ASGI application runner
└── requirements.txt              # System dependencies
```

---

## 3. Mathematical Methodology

### 3.1 Elementary Aggregates (Jevons Geometric Mean)
For each cell $(route \times direction \times airline \times cabin \times horizon)$:
$$I_{\text{Jevons}}^t = \prod_{i=1}^n \left(\frac{p_{t,i}}{p_{0,i}}\right)^{1/n} = \frac{\exp\left(\frac{1}{n}\sum \ln p_{t,i}\right)}{\exp\left(\frac{1}{n}\sum \ln p_{0,i}\right)} \times 100$$

### 3.2 Advance Horizon Weighting
Lead-time weights reflect dynamic booking curves:
- **D+7 (Last Minute):** 35% weight
- **D+15 (Mid Horizon):** 30% weight
- **D+30 (Standard Advance):** 25% weight
- **D+60 (Early Bird):** 10% weight

### 3.3 Outlier Detection
Log-price transformation normalizes right-skewed dynamic airline fare distributions:
$$z_i = \frac{\ln(p_i) - \mu_{\ln(p)}}{\sigma_{\ln(p)}}$$
Observations with $|z_i| > 2.5$ are flagged to the human review queue.

---

## 4. Installation & Quickstart

### Prerequisites
- Python 3.11+
- Modern Web Browser (Chrome, Edge, Firefox, Safari)

### Setup
```bash
# 1. Clone repository
cd c:\Users\Jayant Tyagi\Desktop\BINARY

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Initialize & seed database
python -m backend.seed_data

# 4. Run automated test suite
python -m pytest tests/ -v

# 5. Start production server
python run_server.py
```

Open your browser at **http://127.0.0.1:8000** to access the Executive Dashboard.
Interactive API documentation is available at **http://127.0.0.1:8000/api/docs**.

---

## 5. REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/dashboard/summary` | Today's headline index, DoD/MoM %, coverage %, sourcing % |
| `GET` | `/api/v1/dashboard/daily-indices` | 60-day historical time series of national and sector indices |
| `GET` | `/api/v1/dashboard/parallel-run` | Pearson correlation ($r$), MAPE, and dual comparison series |
| `GET` | `/api/v1/routes` | Monitored route directory with DGCA passenger traffic shares |
| `GET` | `/api/v1/quotes` | Searchable canonical quotes with QC flags and WORM SHA-256 hashes |
| `GET` | `/api/v1/outliers` | Pending z-score outlier moderation queue |
| `POST`| `/api/v1/outliers/{id}/review` | NSO Analyst triage (Approve genuine shock or Reject error) |
| `POST`| `/api/v1/fod/entries` | Guided manual quote submission for FOD field officers |
| `GET` | `/api/v1/cpi/monthly-feed` | Monthly CPI compilation file (`?format=json`, `?format=csv`, `?format=sdmx`) |
| `GET` | `/api/v1/admin/sources` | Scraper fleet health and robots.txt compliance status |
| `POST`| `/api/v1/admin/trigger-run` | Immediate execution of scheduled quotation matrix run |
| `GET` | `/api/v1/admin/audit-logs` | Immutable audit log of all human actions and weight updates |

---

## 6. Statutory Compliance & Standards

- **DPDP Act 2023**: Zero Personally Identifiable Information (PII) collected.
- **Sovereign Cloud Residency**: All datasets reside exclusively on MeitY-empanelled cloud infrastructure (MeghRaj / NIC Data Centres) within India.
- **WORM Auditability**: 100% of historical index calculations are reproducible from raw compressed files stored in `data/worm_store/`.
