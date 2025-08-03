import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert rv.get_json() == {"message": "User Management System"}

def test_create_user_missing_fields(client):
    rv = client.post('/users', json={"name": "Test"})
    assert rv.status_code == 400
    assert "error" in rv.get_json()

def test_search_no_name(client):
    rv = client.get('/search')
    assert rv.status_code == 400
    assert "error" in rv.get_json()

def test_create_and_get_user(client):
    # Create user
    user_data = {"name": "Alice", "email": "alice@example.com", "password": "secret"}
    rv = client.post('/users', json=user_data)
    assert rv.status_code == 201

    # Get all users and check Alice is present
    rv = client.get('/users')
    assert rv.status_code == 200
    users = rv.get_json()
    assert any(u["name"] == "Alice" for u in users)

def test_login_success_and_fail(client):
    # Create user for login
    user_data = {"name": "Bob", "email": "bob@example.com", "password": "bobpass"}
    client.post('/users', json=user_data)

    # Successful login
    rv = client.post('/login', json={"email": "bob@example.com", "password": "bobpass"})
    assert rv.status_code == 200
    assert rv.get_json()["status"] == "success"

    # Failed login
    rv = client.post('/login', json={"email": "bob@example.com", "password": "wrongpass"})
    assert rv.status_code == 401
    assert rv.get_json()["status"] == "failed"           