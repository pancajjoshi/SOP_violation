from fastapi import FastAPI
from src.api.corpus_routes import router as corpus_router
import os

# Get sources from environment
SOURCES = [
    {
        "id": "source1",
        "name": "Example Source 1",
        "url": os.getenv("SOURCE1_URL", "https://api.example1.com/data")
    },
    {
        "id": "source2",
        "name": "Example Source 2",
        "url": os.getenv("SOURCE2_URL", "https://api.example2.com/data")
    }
]

app = FastAPI(title="Corpus Integration Service")

# Include routes
app.include_router(corpus_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Initialize service
@app.on_event("startup")
def startup_event():
    from src.services.corpus_service import CorpusSyncService
    app.state.corpus_service = CorpusSyncService(SOURCES)

# Dependency for service
@app.get("/corpus-service", include_in_schema=False)
def get_corpus_service():
    return app.state.corpus_service
