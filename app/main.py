import time, os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
from prometheus_client import generate_latest
from app.security.zero_trust import ZeroTrustEngine, TrustLevel
from app.security.audit import ForensicLogger
from app.infrastructure.global_dr import global_data_residency_middleware

from app.database import init_db, get_db_status

app = FastAPI(title="FL Platform - Enterprise", version="2.0")
zero_trust = ZeroTrustEngine()
forensic_logger = ForensicLogger()

@app.on_event("startup")
async def startup_event():
    await init_db()

app.middleware("http")(global_data_residency_middleware)

@app.middleware("http")
async def security_middleware(request: Request, call_next):
    start = time.time()
    user_id = request.headers.get("X-User-ID", "anonymous")
    client_host = request.client.host if request.client else "127.0.0.1"
    ip = request.headers.get("X-Forwarded-For", client_host)
    
    if await zero_trust.evaluate(user_id, request.url.path, ip) == TrustLevel.BLOCKED:
        forensic_logger.log_access_denied(user_id, ip, request.url.path)
        raise HTTPException(403, "Zero-Trust Denial")
        
    response = await call_next(request)
    response.headers["X-Data-Region"] = os.getenv("AWS_REGION", "us-east-1")
    return response

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "Federated Learning Platform - Enterprise Edition v2.0",
        "supabase": await get_db_status()
    }

@app.get("/db-status")
async def db_status():
    return await get_db_status()

@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type="text/plain")
