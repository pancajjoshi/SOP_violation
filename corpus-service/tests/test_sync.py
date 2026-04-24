import pytest
import asyncio
from unittest.mock import patch, MagicMock
from datetime import datetime
from src.main import CorpusSyncService, CorpusEntry

@pytest.fixture
def mock_sources():
    return [
        {
            "id": "test_source",
            "name": "Test Source",
            "url": "https://example.com/api/data"
        }
    ]

@pytest.fixture
def sample_entries():
    return [
        {
            "id": "1",
            "content": "Test content 1",
            "title": "Test Title 1"
        },
        {
            "id": "2",
            "content": "Test content 2",
            "title": "Test Title 2"
        }
    ]

@patch('src.main.httpx.AsyncClient.get')
@pytest.mark.asyncio
async def test_fetch_from_source_success(mock_get, mock_sources, sample_entries):
    # Arrange
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = sample_entries
    mock_get.return_value.__aenter__.return_value = mock_response
    
    service = CorpusSyncService(mock_sources)
    
    # Act
    result = await service.fetch_from_source(mock_sources[0])
    
    # Assert
    assert len(result) == 2
    assert result[0]['id'] == '1'
    mock_get.assert_called_once_with(mock_sources[0]['url'], timeout=30.0)

@patch('src.main.httpx.AsyncClient.get')
@pytest.mark.asyncio
async def test_fetch_from_source_failure(mock_get, mock_sources):
    # Arrange
    mock_get.side_effect = Exception("Network error")
    service = CorpusSyncService(mock_sources)
    
    # Act
    result = await service.fetch_from_source(mock_sources[0])
    
    # Assert
    assert result == []

@patch('src.main.SessionLocal')
def test_store_entries_new(mock_session_local, mock_sources, sample_entries):
    # Arrange
    mock_db = MagicMock()
    mock_session_local.return_value = mock_db
    mock_db.query.return_value.filter.return_value.first.return_value = None
    
    service = CorpusSyncService(mock_sources)
    service.db = mock_db
    
    # Act
    service.store_entries(mock_sources[0]['id'], sample_entries)
    
    # Assert
    assert mock_db.add.call_count == 2
    mock_db.commit.assert_called_once()

@patch('src.main.SessionLocal')
def test_store_entries_update(mock_session_local, mock_sources, sample_entries):
    # Arrange
    mock_db = MagicMock()
    mock_session_local.return_value = mock_db
    mock_existing = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_existing
    
    service = CorpusSyncService(mock_sources)
    service.db = mock_db
    
    # Act
    service.store_entries(mock_sources[0]['id'], sample_entries)
    
    # Assert
    assert mock_existing.content == sample_entries[0]['content']
    assert mock_db.add.call_count == 0
    mock_db.commit.assert_called_once()

@patch.object(CorpusSyncService, 'fetch_from_source')
@patch.object(CorpusSyncService, 'store_entries')
@pytest.mark.asyncio
async def test_sync_all_sources(mock_store, mock_fetch, mock_sources, sample_entries):
    # Arrange
    mock_fetch.return_value = sample_entries
    service = CorpusSyncService(mock_sources)
    
    # Act
    await service.sync_all_sources()
    
    # Assert
    mock_fetch.assert_called_once_with(mock_sources[0])
    mock_store.assert_called_once_with(mock_sources[0]['id'], sample_entries)
