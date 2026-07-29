from prometheus_client import Counter, Histogram
request_count = Counter('fl_http_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
request_duration = Histogram('fl_http_request_duration_seconds', 'Latency', ['method', 'endpoint'])
