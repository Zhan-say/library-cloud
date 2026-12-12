from app import app


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_index():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["service"] == "library-catalog"


def test_search_books():
    client = app.test_client()
    response = client.get("/books?q=абай")
    data = response.get_json()
    assert response.status_code == 200
    assert data["count"] == 1


def test_book_not_found():
    client = app.test_client()
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.get_json()["error"] == "book not found"


def test_version():
    client = app.test_client()
    response = client.get("/version")
    assert response.status_code == 200
    assert "version" in response.get_json()
