from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.health import router as health_router
from app.routers.donations import router as donations_router
from app.routers.donors import router as donors_router
from app.routers.risk_alerts import router as risk_alerts_router

app = FastAPI(title="Appleseed Backend", version="0.1.0")

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔹 Routers

app.include_router(health_router, prefix="/health", tags=["health"])
app.include_router(donations_router, prefix="/donations", tags=["donations"])
app.include_router(donors_router, prefix="/donors", tags=["donors"])
app.include_router(risk_alerts_router, prefix="/risk-alerts", tags=["risk-alerts"])