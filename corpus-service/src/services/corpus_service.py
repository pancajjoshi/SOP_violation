import asyncio
import logging
from datetime import datetime
from typing import List, Dict
import httpx
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import JSONB
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/corpusdb")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class CorpusEntry(Base):
    __tablename__ = "corpus_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String, index=True)
    content = Column(Text)
    metadata_json = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Add index for source_id lookups
    __table_args__ = (Index('idx_corpus_source_id', 'source_id'),)


Base.metadata.create_all(bind=engine)


class CorpusSyncService:
    def __init__(self, sources: List[Dict]):
        self.sources = sources
        self.db = SessionLocal()
    
    async def fetch_from_source(self, source: Dict) -> List[Dict]:
        """Fetch data from an external corpus source"""
        try:
            async with httpx.AsyncClient() as client:
                res = await client.get(source["url"], timeout=30.0)
                res.raise_for_status()
                data = res.json()
                logger.info(f"Fetched {len(data)} entries from {source['name']}")
                return data
        except httpx.RequestError as e:
            logger.error(f"Request error fetching from {source['name']}: {str(e)}")
            raise
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error {e.response.status_code} fetching from {source['name']}: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching from {source['name']}: {str(e)}")
            raise
    
    def store_entries(self, source_id: str, entries: List[Dict]) -> int:
        """Store fetched entries in the database"""
        try:
            stored_count = 0
            for entry in entries:
                # Create new entry
                db_entry = CorpusEntry(
                    source_id=source_id,
                    content=entry.get("content", ""),
                    metadata_json=entry.get("metadata", {})
                )
                self.db.add(db_entry)
                stored_count += 1
            
            self.db.commit()
            logger.info(f"Stored {stored_count} entries from source {source_id}")
            return stored_count
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error storing entries from source {source_id}: {str(e)}")
            raise
    
    def get_db_session(self):
        """Get database session"""
        return self.db
