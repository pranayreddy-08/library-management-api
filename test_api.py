import pytest
from fastapi.testclient import TestClient
from main4 import app
from database import get_db
from test_database import TestingSessionLocal
from models import Book
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client():
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()

def test_get_books(client):
    response = client.get("/books/")
    assert response.status_code == 200

def test_invalid_book(client):
    response = client.get("/books/abc")
    assert response.status_code == 422
    
@pytest.fixture
def sample_book():
    with TestingSessionLocal() as db:
        book = Book(
            title="Test Python Book",
            author="Test Author",
            total_copies=5,
            available_copies=5
        )

        db.add(book)
        db.commit()
        db.refresh(book)

        book_id = book.id

        try:
            yield book_id
        finally:
            db.delete(book)
            db.commit()
def test_get_book(client, sample_book):
    response = client.get(f"/books/{sample_book}")

    assert response.status_code == 200
    assert response.json()["title"] == "Test Python Book"
    assert response.json()["available_copies"] == 5