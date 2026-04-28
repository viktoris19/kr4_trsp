import pytest
from httpx import ASGITransport, AsyncClient
from main import app, db, _id_seq
from itertools import count

@pytest.fixture
async def client():
    db.clear()
    import main
    main._id_seq = count(start=1)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport,base_url = "http://test") as client:
        yield client

        