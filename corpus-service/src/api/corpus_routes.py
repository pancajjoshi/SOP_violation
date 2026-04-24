from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Dict
import os
import logging

from ..services.corpus_service import CorpusSyncService
from ..database import get_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer()

# Get API key from environment
API_KEY = os.getenv("CORPUS_API_KEY")

router = APIRouter(prefix="/corpus", tags=["corpus"])

def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.credentials != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/sources", response_model=List[Dict], dependencies=[Depends(verify_api_key)])
def get_sources(service: CorpusSyncService = Depends()):
    """Get list of configured corpus sources"""
    try:
        return service.sources
    except Exception as e:
        logger.error(f"Error fetching sources: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/sync/{source_id}", response_model=Dict, dependencies=[Depends(verify_api_key)])
async def sync_source(source_id: str, service: CorpusSyncService = Depends()):
    """Trigger synchronization with a specific corpus source"""
    try:
        # Find the source by ID
        source = next((s for s in service.sources if s["id"] == source_id), None)
        if not source:
            raise HTTPException(status_code=404, detail="Source not found")
        
        # Fetch data from source
        data = await service.fetch_from_source(source)
        
        # Store in database
        stored_count = service.store_entries(source_id, data)
        
        return {
            "message": f"Successfully synced {len(data)} entries from {source['name']}",
            "stored_count": stored_count
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error syncing source {source_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/sync-all", response_model=Dict, dependencies=[Depends(verify_api_key)])
async def sync_all_sources(service: CorpusSyncService = Depends()):
    """Trigger synchronization with all corpus sources"""
    try:
        total_stored = 0
        results = []
        
        for source in service.sources:
            try:
                data = await service.fetch_from_source(source)
                stored_count = service.store_entries(source["id"], data)
                total_stored += stored_count
                results.append({
                    "source": source["name"],
                    "fetched": len(data),
                    "stored": stored_count
                })
            except Exception as e:
                logger.error(f"Error syncing source {source['name']}: {str(e)}")
                results.append({
                    "source": source["name"],
                    "error": str(e)
                })
        
        return {
            "message": f"Sync completed. Stored {total_stored} entries across {len(service.sources)} sources",
            "results": results
        }
    except Exception as e:
        logger.error(f"Error during sync-all: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
