import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
import sys
import os

# Add api directory to import paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from core.database.session import DatabaseManager
from core.database.transaction import TransactionManager, UnitOfWork
from core.repositories.base import GenericRepository
from core.models.foundation import User

@pytest.mark.asyncio
async def test_transaction_manager_success():
    mock_session = AsyncMock()
    mock_session.in_transaction = MagicMock(return_value=False)
    
    async with TransactionManager(mock_session):
        pass
        
    mock_session.begin.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.rollback.assert_not_called()

@pytest.mark.asyncio
async def test_transaction_manager_rollback():
    mock_session = AsyncMock()
    mock_session.in_transaction = MagicMock(return_value=False)

    
    with pytest.raises(ValueError):
        async with TransactionManager(mock_session):
            raise ValueError("Test Error")
            
    mock_session.begin.assert_called_once()
    mock_session.commit.assert_not_called()
    mock_session.rollback.assert_called_once()

@pytest.mark.asyncio
async def test_unit_of_work_success():
    mock_session = AsyncMock()
    mock_session.in_transaction = MagicMock(return_value=False)
    
    async with UnitOfWork(mock_session):
        pass
        
    mock_session.begin.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.close.assert_called_once()

@pytest.mark.asyncio
async def test_generic_repository_create():
    mock_session = AsyncMock()
    repo = GenericRepository(mock_session, User)
    
    user = User(id=uuid4(), username="testuser", email="test@example.com")
    await repo.create(user)
    
    mock_session.add.assert_called_once_with(user)

@pytest.mark.asyncio
async def test_generic_repository_delete_soft():
    mock_session = MagicMock()
    repo = GenericRepository(mock_session, User)
    
    # Create object instance mimicking User soft deletion mixin
    user = User(id=uuid4(), username="testuser", email="test@example.com", is_deleted=False)
    await repo.delete(user)
    
    assert user.is_deleted is True
    mock_session.add.assert_called_once_with(user)
