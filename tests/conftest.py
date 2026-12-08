import asyncio
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.agent.runner import manager
from app.main import app
from app.storage import database as db


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_ACCESS_KEY", "test-access-key-" + "x" * 32)
    from app.api import google_accounts
    monkeypatch.setattr(google_accounts, 'settings', SimpleNamespace(credentials_dir=tmp_path / 'credentials', public_base_url=''))
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setattr(db, 'async_engine', engine)
    monkeypatch.setattr(db, 'async_session_factory', sessionmaker(engine, class_=AsyncSession, expire_on_commit=False))
    monkeypatch.setattr(db, '_write_lock', asyncio.Lock())
    manager.active = manager.job = None
    manager._lock = asyncio.Lock()
    from app.agent import runner
    monkeypatch.setattr(runner, "_settle_lock", asyncio.Lock())
    return engine


@pytest.fixture
async def client(isolated_db):
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test', headers={'Authorization': 'Bearer test-access-key-' + 'x' * 32}) as client:
            yield client


PROFILE = {
    'name': 'Test User', 'email': 'user@example.com', 'phone': '',
    'address': {'street': '', 'city': '', 'state': '', 'pincode': '', 'country': ''},
    'college': 'IIT Bombay', 'degree': 'Aerospace Engineering', 'graduation_year': 2028,
    'skills': ['Python'], 'linkedin': '', 'github': '',
}
