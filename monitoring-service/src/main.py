import os
import logging
from fastapi import FastAPI
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(title="Monitoring Service")

# Prometheus metrics
REQUEST_COUNT = Counter('requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('request_duration_seconds', 'Request duration', ['method', 'endpoint'])
ACTIVE_CONNECTIONS = Gauge('active_connections', 'Number of active connections')

# Middleware to track request metrics
@app.middleware("http")
async def metrics_middleware(request, call_next):
    method = request.method
    endpoint = request.url.path
    
    # Increment active connections
    ACTIVE_CONNECTIONS.inc()
    
    # Record start time
    start_time = time.time()
    
    try:
        # Process request
        response = await call_next(request)
        status = response.status_code
        return response
    except Exception as e:
        # Set error status
        status = 500
        raise e
    finally:
        # Decrement active connections
        ACTIVE_CONNECTIONS.dec()
        
        # Record duration
        duration = time.time() - start_time
        REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(duration)
        
        # Increment request count
        REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=status).inc()

@app.get("/metrics")
async def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
