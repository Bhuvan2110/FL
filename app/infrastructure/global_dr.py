import os
from fastapi import Request
try:
    import geoip2.database
except ImportError:
    geoip2 = None

class DataResidencyRouter:
    def __init__(self):
        self.reader = None
        if geoip2 and os.path.exists('/opt/geoip/GeoLite2-City.mmdb'):
            try:
                self.reader = geoip2.database.Reader('/opt/geoip/GeoLite2-City.mmdb')
            except Exception:
                self.reader = None

    def get_jurisdiction(self, ip: str) -> str:
        if not self.reader:
            return "US"
        try:
            return "EU" if self.reader.city(ip).country.is_in_european_union else "US"
        except Exception:
            return "US"

async def global_data_residency_middleware(request: Request, call_next):
    client_host = request.client.host if request.client else "127.0.0.1"
    ip = request.headers.get("X-Forwarded-For", client_host)
    jur = DataResidencyRouter().get_jurisdiction(ip)
    request.state.jurisdiction = jur
    response = await call_next(request)
    return response
