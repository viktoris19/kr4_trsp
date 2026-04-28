import pytest
from fastapi.testclient import TestClient
from main import app, db
from faker import Faker

fake = Faker()

@pytest.fixture
def client():
    db.clear()
    from main import _id_seq
    import main
    main._id_seq = main.count(start=1)
    with TestClient(app) as test_client:
        yield test_client

def test_create_user_success(client):
    response = client.post("/users", json={"username":"alice", "age": 30})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["username"] == "alice"
    assert data["age"] == 30

def test_create_user_invalid_data(client):
    response = client.post("/users", json = {"username":"bob"})
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any("age" in str(e) for e in errors)

def test_get_existing_user(client):
    client.post("/users", json={"username":"charlie", "age":25})
    response = client.get("/users/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["username"] == "charlie"
    assert data["age"] == 25

def test_get_nonexistent_user(client):
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_delete_existing_user(client):
    client.post("/users", json={"username": "diana", "age": 28})
    response = client.delete("/users/1")
    assert response.status_code == 204
    get_response = client.get("/users/1")
    assert get_response.status_code == 404

def test_delete_already_deleted_user(client):
    client.post("/users", json={"username": "eve", "age": 22})
    response = client.delete("/users/1")
    response2 = client.delete("/users/1")
    assert response2.status_code == 404
    assert response2.json()["detail"] == "User not found"

@pytest.mark.asyncio
async def test_create_user_success(client):
    username = fake.user_name()
    age = fake.random_int(min=18, max=99)
    response = await client.post("/users", json={"username": username, "age": age})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["username"] == username
    assert data["age"] == age

@pytest.mark.asyncio
async def test_create_user_invalid_data(client):
    response = await client.post("/users", json={"username": "bob"})
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any("age" in str(e) for e in errors)

@pytest.mark.asyncio
async def test_get_existing_user(client):
    username = fake.user_name()
    age = fake.random_int(min=20, max=50)
    await client.post("/users", json={"username": username, "age": age})
    response = await client.get("/users/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["username"] == username
    assert data["age"] == age

@pytest.mark.asyncio
async def test_get_nonexistent_user(client):
    response = await client.get("/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

@pytest.mark.asyncio
async def test_delete_existing_user(client):
    username = fake.user_name()
    age = fake.random_int(min=18, max=99)
    await client.post("/users", json={"username": username, "age": age})
    response = await client.delete("/users/1")
    assert response.status_code == 204
    get_response = await client.get("/users/1")
    assert get_response.status_code == 404

@pytest.mark.asyncio
async def test_delete_nonexistent_user(client):
    response = await client.delete("/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"