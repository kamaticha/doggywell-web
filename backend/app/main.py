"""FastAPI entry point."""
from contextlib import asynccontextmanager
import logging

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import api_router
from .db import init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s - %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="DOGGYWELL API",
    description="ระบบประเมินสุขภาพสุนัขเบื้องต้นด้วย AI ผ่าน LINE OA",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # LIFF may serve from an unknown origin during dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

# Serve LIFF frontend from the same backend host.
# Path resolves relative to the backend/ working directory.
_liff_dir = Path(__file__).resolve().parents[2] / "frontend" / "liff"
if _liff_dir.exists():
    app.mount("/liff", StaticFiles(directory=str(_liff_dir), html=True), name="liff")
