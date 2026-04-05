from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()

from app.services.db.factory import get_db_service
from app.api import health, domains, lessons, assignments, chat, ingest, dashboard

db = get_db_service()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.connect()
    app.state.db = db
    yield
    await db.disconnect()


app = FastAPI(
    title="OSED Tutor API",
    version=os.getenv("APP_VERSION", "0.1.0"),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://192.168.20.8:5173",  # VM's LAN IP
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router,     prefix="/api")
app.include_router(domains.router,    prefix="/api")
app.include_router(lessons.router,    prefix="/api")
app.include_router(assignments.router,prefix="/api")
app.include_router(chat.router,       prefix="/api")
app.include_router(ingest.router,     prefix="/api")
app.include_router(dashboard.router,  prefix="/api")