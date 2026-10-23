"""
RT-API Production Server Entry Point
Initializes Database, Seeds Reference Data, mounts FastAPI Router and Static Frontend,
and runs Uvicorn ASGI Server.
"""

import sys
import uvicorn
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.config import settings
from backend.database import init_db
from backend.seed_data import seed_database
from backend.api.router import router as api_v1_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[BOOTSTRAP] Initializing {settings.APP_NAME} v{settings.APP_VERSION}...")
    init_db()
    seed_database()
    print("[BOOTSTRAP] Database and statistical models fully initialized and ready.")
    yield

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Automated Web Scraping of Airline & OTA Portals for Augmentation of the Consumer Price Index (CPI). Ministry of Statistics & Programme Implementation (MoSPI), Government of India.",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include REST API router
app.include_router(api_v1_router)

# Mount Frontend static files
frontend_dir = settings.BASE_DIR / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

    @app.get("/")
    def serve_frontend_index():
        return FileResponse(frontend_dir / "index.html")

    @app.get("/privacy")
    def serve_privacy():
        return FileResponse(frontend_dir / "privacy.html")

    @app.get("/terms")
    def serve_terms():
        return FileResponse(frontend_dir / "terms.html")

    @app.get("/methodology")
    def serve_methodology():
        return FileResponse(frontend_dir / "methodology.html")

    @app.get("/robots.txt")
    def serve_robots():
        return FileResponse(frontend_dir / "robots.txt", media_type="text/plain")

    @app.get("/sitemap.xml")
    def serve_sitemap():
        return FileResponse(frontend_dir / "sitemap.xml", media_type="application/xml")

    @app.get("/favicon.svg")
    def serve_favicon():
        return FileResponse(frontend_dir / "favicon.svg", media_type="image/svg+xml")

if __name__ == "__main__":
    import os
    import socket
    import argparse

    parser = argparse.ArgumentParser(description="Run RT-API server")
    parser.add_argument("--port", type=int, default=None, help="Port to bind (default: 8000 or next available)")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind (default: 127.0.0.1)")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    args, _ = parser.parse_known_args()

    host = args.host
    port = args.port or int(os.environ.get("PORT", 8000))

    def is_port_in_use(h: str, p: int) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex((h, p)) == 0

    if args.port is None and is_port_in_use(host, port):
        print(f"[PORT CHECK] Port {port} is currently in use.")
        for candidate in range(8001, 8020):
            if not is_port_in_use(host, candidate):
                print(f"[PORT CHECK] Auto-allocating available port {candidate}")
                port = candidate
                break

    print(f"[STARTUP] Serving RT-API on http://{host}:{port}")
    uvicorn.run("run_server:app", host=host, port=port, reload=args.reload)

