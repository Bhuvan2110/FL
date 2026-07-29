import os
import logging
from typing import Dict, Any

logger = logging.getLogger("database")

SUPABASE_URL = os.getenv("SUPABASE_URL", "https://npyzqcjezsbtglewzfaw.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")

pool = None

async def init_db():
    global pool
    if DATABASE_URL:
        try:
            import asyncpg
            pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
            logger.info("Connected to Supabase PostgreSQL database.")
        except Exception as e:
            logger.warning(f"Database connection deferred: {e}")

async def get_db_status() -> Dict[str, Any]:
    status = {
        "supabase_url": SUPABASE_URL,
        "database_configured": bool(DATABASE_URL),
        "connected": False
    }
    if pool:
        try:
            async with pool.acquire() as conn:
                res = await conn.fetchval("SELECT 1")
                status["connected"] = (res == 1)
        except Exception as e:
            status["error"] = str(e)
    return status
